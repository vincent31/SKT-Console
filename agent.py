import json
import shlex
import subprocess
from pathlib import Path
from typing import Any

from ollama import chat

from config import (
    ALLOWED_COMMANDS,
    COMMAND_TIMEOUT,
    MAX_FILE_SIZE,
    MAX_ITERATIONS,
    MODEL_NAME,
    NUM_CTX,
    WORKSPACE_DIR,
)

def safe_path(relative_path: str) -> Path:
    """Retourne un chemin situé obligatoirement dans le workspace."""
    
    candidate = (WORKSPACE_DIR / relative_path).resolve()

    try:
        candidate.relative_to(WORKSPACE_DIR)
    except ValueError as exc:
        raise ValueError(
            f"Accès interdit en dehors du workspace : {relative_path}"
        ) from exc

    return candidate


def list_files(path: str = ".") -> dict[str, Any]:
    """Liste les fichiers et dossiers du workspace."""

    target = safe_path(path)

    if not target.exists():
        return {
            "success": False,
            "error": f"Le chemin n'existe pas : {path}",
        }

    if not target.is_dir():
        return {
            "success": False,
            "error": f"Le chemin n'est pas un dossier : {path}",
        }

    entries = []

    for item in sorted(target.rglob("*")):
        relative = item.relative_to(WORKSPACE_DIR)

        entries.append(
            {
                "path": str(relative),
                "type": "directory" if item.is_dir() else "file",
            }
        )

    return {
        "success": True,
        "entries": entries,
    }
    
def read_file(path: str) -> dict[str, Any]:
    """Lit un fichier texte du workspace."""

    target = safe_path(path)

    if not target.exists():
        return {
            "success": False,
            "error": f"Le fichier n'existe pas : {path}",
        }

    if not target.is_file():
        return {
            "success": False,
            "error": f"Le chemin n'est pas un fichier : {path}",
        }

    size = target.stat().st_size

    if size > MAX_FILE_SIZE:
        return {
            "success": False,
            "error": (
                f"Fichier trop volumineux : {size} octets. "
                f"Limite : {MAX_FILE_SIZE} octets."
            ),
        }

    try:
        content = target.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return {
            "success": False,
            "error": "Le fichier n'est pas un fichier texte UTF-8.",
        }

    return {
        "success": True,
        "path": path,
        "content": content,
    }

def write_file(path: str, content: str) -> dict[str, Any]:
    """Crée ou remplace un fichier dans le workspace."""

    target = safe_path(path)

    if len(content.encode("utf-8")) > MAX_FILE_SIZE:
        return {
            "success": False,
            "error": "Le contenu dépasse la taille maximale autorisée.",
        }

    action = "remplacer" if target.exists() else "créer"

    print()
    print(f"L'agent demande l'autorisation de {action} : {path}")
    print("-" * 60)
    print(content[:3000])

    if len(content) > 3000:
        print("\n[aperçu tronqué]")

    print("-" * 60)

    confirmation = input(
        "Autoriser cette modification ? [o/N] "
    ).strip().lower()

    if confirmation not in {"o", "oui", "y", "yes"}:
        return {
            "success": False,
            "error": "Modification refusée par l'utilisateur.",
        }

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")

    return {
        "success": True,
        "path": path,
        "message": f"Fichier enregistré : {path}",
    }

def run_command(command: str) -> dict[str, Any]:
    """Exécute une commande autorisée dans le workspace."""

    try:
        arguments = shlex.split(command, posix=False)
    except ValueError as exc:
        return {
            "success": False,
            "error": f"Commande invalide : {exc}",
        }

    if not arguments:
        return {
            "success": False,
            "error": "La commande est vide.",
        }

    executable = Path(arguments[0]).name.lower()

    if executable not in ALLOWED_COMMANDS:
        return {
            "success": False,
            "error": (
                f"Commande interdite : {executable}. "
                f"Commandes autorisées : {sorted(ALLOWED_COMMANDS)}"
            ),
        }

    print()
    print(f"L'agent souhaite exécuter : {command}")

    confirmation = input(
        "Autoriser la commande ? [o/N] "
    ).strip().lower()

    if confirmation not in {"o", "oui", "y", "yes"}:
        return {
            "success": False,
            "error": "Exécution refusée par l'utilisateur.",
        }

    try:
        result = subprocess.run(
            arguments,
            cwd=WORKSPACE_DIR,
            capture_output=True,
            text=True,
            timeout=COMMAND_TIMEOUT,
            shell=False,
        )

    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "error": (
                f"La commande a dépassé la limite "
                f"de {COMMAND_TIMEOUT} secondes."
            ),
        }

    except OSError as exc:
        return {
            "success": False,
            "error": f"Impossible d'exécuter la commande : {exc}",
        }

    return {
        "success": result.returncode == 0,
        "return_code": result.returncode,
        "stdout": result.stdout[-10_000:],
        "stderr": result.stderr[-10_000:],
    }

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": (
                "Liste récursivement les fichiers et dossiers "
                "dans le workspace."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": (
                            "Chemin relatif dans le workspace. "
                            "Utiliser '.' pour la racine."
                        ),
                    }
                },
                "required": [],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Lit le contenu UTF-8 d'un fichier.",
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                        "description": "Chemin relatif du fichier.",
                    }
                },
                "required": ["path"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": (
                "Crée ou remplace un fichier après confirmation "
                "de l'utilisateur."
                "Le paramètre path est obligatoire et doit contenir "
                "le chemin relatif complet du fichier."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "path": {
                        "type": "string",
                    "description": (
                        "Chemin relatif obligatoire du fichier "
                        "dans le workspace, par exemple "
                        "'Client_udp/src/network/udp_client.py'."
                    ),

                    },
                    "content": {
                        "type": "string",
                        "description": "Contenu complet du fichier.",
                    },
                },
                "required": ["path", "content"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "run_command",
            "description": (
                "Exécute une commande autorisée dans le workspace "
                "après confirmation de l'utilisateur."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "command": {
                        "type": "string",
                        "description": (
                            "Commande complète, par exemple "
                            "'python hello.py'."
                        ),
                    }
                },
                "required": ["command"],
            },
        },
    },
]

TOOL_FUNCTIONS = {
    "list_files": list_files,
    "read_file": read_file,
    "write_file": write_file,
    "run_command": run_command,
}

TOOL_FUNCTIONS = {
    "list_files": list_files,
    "read_file": read_file,
    "write_file": write_file,
    "run_command": run_command,
}


# ============================================================
# Point 9 - System Prompt
# ============================================================

SYSTEM_PROMPT = """
Tu es un agent de codage local.

Tu peux inspecter, lire, créer et modifier des fichiers
uniquement dans le workspace fourni.

Tu peux également exécuter certaines commandes autorisées.

Règles :

1. Commence par inspecter les fichiers existants si nécessaire.

2. Lis les fichiers pertinents avant de les modifier.

3. N'invente pas le contenu d'un fichier que tu n'as pas lu.

4. Utilise write_file pour toute modification de fichier.

5. Utilise run_command pour tester ou exécuter le code.

6. Ne tente jamais d'accéder à des fichiers situés
   en dehors du workspace.

7. Ne tente jamais de contourner les restrictions
   imposées par les outils.

8. Explique brièvement ce que tu fais.

9. Après une modification importante, teste le résultat
   lorsque cela est possible.

10. Si une opération échoue, analyse l'erreur avant
    de proposer une nouvelle action.


Règles supplémentaires pour les outils :

- Pour lire un fichier, utilise read_file.
- Pour explorer le projet, utilise list_files.
- Pour modifier un fichier, utilise write_file.
- Pour exécuter un programme, utilise run_command.

Privilégie les appels d'outils natifs.

Si tu ne peux pas utiliser les appels natifs,
retourne uniquement un objet JSON valide :

{
    "name": "read_file",
    "arguments": {
        "path": "spec/Spec_EN.md"
    }
}

N'ajoute aucun texte avant ou après cet objet JSON.

Après réception du résultat d'un outil,
continue la tâche demandée.

Ne considère jamais qu'un fichier a été lu
tant que read_file n'a pas retourné son contenu.

"""

def execute_tool(tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """
    Exécute un outil demandé par le modèle.

    Args:
        tool_name: Nom de l'outil à exécuter.
        arguments: Arguments transmis par le modèle.

    Returns:
        Résultat de l'exécution de l'outil.
    """

    tool_function = TOOL_FUNCTIONS.get(tool_name)

    if tool_function is None:
        return {
            "success": False,
            "error": f"Outil inconnu : {tool_name}",
        }

    try:
        return tool_function(**arguments)

    except TypeError as exc:
        return {
            "success": False,
            "error": (
                f"Arguments invalides pour l'outil "
                f"{tool_name} : {exc}"
            ),
        }

    except Exception as exc:
        return {
            "success": False,
            "error": (
                f"Erreur pendant l'exécution de "
                f"{tool_name} : {exc}"
            ),
        }
        

def extract_json_tool_call(content: str) -> dict | None:
    """
    Extrait un appel d'outil JSON depuis une réponse texte.

    Retourne None si la réponse ne contient pas
    un appel d'outil valide.
    """

    if not content:
        return None

    try:
        data = json.loads(content.strip())
    except json.JSONDecodeError:
        return None

    if not isinstance(data, dict):
        return None

    name = data.get("name")
    arguments = data.get("arguments")

    if not isinstance(name, str):
        return None

    if not isinstance(arguments, dict):
        return None

    if name not in TOOL_FUNCTIONS:
        return None

    return {
        "name": name,
        "arguments": arguments
    }     

def extract_json_tool_calls(content: str) -> list[dict]:
    """
    Recherche des appels d'outils JSON dans une réponse texte.

    Accepte :
    - un objet JSON unique ;
    - une liste d'objets JSON ;
    - un bloc Markdown ```json.

    Retourne une liste vide si aucun appel valide n'est trouvé.
    """

    if not content:
        return []

    text = content.strip()

    # Supprimer les délimiteurs Markdown éventuels.
    if text.startswith("```"):
        lines = text.splitlines()

        if len(lines) >= 2 and lines[-1].strip() == "```":
            text = "\n".join(lines[1:-1]).strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        return []

    if isinstance(data, dict):
        data = [data]

    if not isinstance(data, list):
        return []

    calls = []

    for item in data:

        if not isinstance(item, dict):
            return []

        # Accepter le format direct ou imbriqué.
        function = item.get("function", item)

        if not isinstance(function, dict):
            return []

        name = function.get("name")
        arguments = function.get("arguments", {})

        if isinstance(arguments, str):
            try:
                arguments = json.loads(arguments)
            except json.JSONDecodeError:
                return []

        if (
            not isinstance(name, str)
            or name not in TOOL_FUNCTIONS
            or not isinstance(arguments, dict)
        ):
            return []

        calls.append({
            "name": name,
            "arguments": arguments
        })

    return calls

def run_agent(user_request: str) -> None:
    """
    Exécute une demande avec support du tool calling
    natif Ollama et des appels JSON textuels.
    """

    messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        },
        {
            "role": "user",
            "content": user_request
        }
    ]

    for iteration in range(1, MAX_ITERATIONS + 1):

        print(
            f"\n--- Étape {iteration}/{MAX_ITERATIONS} ---"
        )

        # 1. Interroger le modèle Ollama.
        response = chat(
            model=MODEL_NAME,
            messages=messages,
            tools=TOOLS
        )

        assistant_message = response.message

        # 2. Ajouter la réponse à l'historique.
        messages.append(assistant_message)

        # 3. Rechercher les appels natifs.
        native_calls = assistant_message.tool_calls or []

        calls = []

        if native_calls:

            print("Mode : tool calling natif")

            for tool_call in native_calls:

                name = tool_call.function.name
                arguments = tool_call.function.arguments or {}

                if isinstance(arguments, str):
                    try:
                        arguments = json.loads(arguments)
                    except json.JSONDecodeError:
                        arguments = None

                calls.append({
                    "name": name,
                    "arguments": arguments
                })

            call_mode = "native"

        else:

            # 4. Rechercher les appels JSON textuels.
            calls = extract_json_tool_calls(
                assistant_message.content or ""
            )

            call_mode = "json"

            if calls:
                print("Mode : tool calling JSON")

        # 5. Aucune demande d'outil : réponse finale.
        if not calls:

            print("\nRéponse de l'agent :")
            print(assistant_message.content or "")

            return

        # 6. Exécuter les outils demandés.
        for call in calls:

            tool_name = call["name"]
            arguments = call["arguments"]

            print(f"\nOutil demandé : {tool_name}")
            print(f"Arguments : {arguments}")

            if not isinstance(arguments, dict):

                result = {
                    "success": False,
                    "error": "Arguments invalides."
                }

            else:

                # execute_tool conserve les protections
                # et confirmations existantes.
                result = execute_tool(
                    tool_name,
                    arguments
                )

            print("\nRésultat :")

            print(
                json.dumps(
                    result,
                    indent=2,
                    ensure_ascii=False
                )
            )

            # 7. Renvoyer le résultat au modèle.
            result_json = json.dumps(
                result,
                ensure_ascii=False
            )

            if call_mode == "native":

                # Retour standard d'un appel natif.
                messages.append({
                    "role": "tool",
                    "tool_name": tool_name,
                    "content": result_json
                })

            else:

                # Retour compatible avec un appel JSON
                # produit sous forme de texte.
                messages.append({
                    "role": "user",
                    "content": (
                        f"L'outil {tool_name} a été exécuté.\n"
                        f"Résultat JSON :\n{result_json}\n\n"
                        "Continue la tâche en utilisant "
                        "ce résultat. Ne prétends pas avoir "
                        "exécuté une action non confirmée."
                    )
                })

        # La boucle continue automatiquement.
        # Le modèle reçoit les résultats des outils.

    print(
        "\nArrêt de sécurité : "
        "le nombre maximal d'itérations a été atteint."
    )

def main() -> None:
    """Lance l'interface interactive de l'agent local."""

    print("=" * 60)
    print("Agent de codage local")
    print("=" * 60)

    print(f"Modèle utilisé : {MODEL_NAME}")
    print(f"Workspace : {WORKSPACE_DIR}")
    print()

    print("Décrivez la tâche à réaliser.")
    print("Tapez 'quitter' ou 'exit' pour arrêter l'agent.")

    while True:
        print()

        try:
            user_request = input("Vous > ").strip()

        except (EOFError, KeyboardInterrupt):
            print("\nArrêt de l'agent.")
            break

        if not user_request:
            continue

        if user_request.lower() in {
            "quitter",
            "quit",
            "exit",
            "q",
        }:
            print("Arrêt de l'agent.")
            break

        try:
            run_agent(user_request)

        except KeyboardInterrupt:
            print("\nOpération interrompue par l'utilisateur.")

        except Exception as exc:
            print(
                "\nUne erreur inattendue s'est produite : "
                f"{exc}"
            )


if __name__ == "__main__":
    main()
    
    




