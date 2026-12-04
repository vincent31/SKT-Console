# Spécification du développement 

## 1. Objectif 

Nom projet: FSK-Console (Flight Sim Kit) 
Nom sous-projet: Commander sender 
Sous Projet description : 
    - client udp
    - Permet d'envoyer des commandes Get Set et Info à un serveur proxy connecté à flight simulator
    - Interface utilisateur en ligne de commande
  

Développer une application Python permettant: 
- A partir d'une console intégrée, d'envoyer des commandes Get Set et Info à un serveur proxy connecté à flight simulator
- D'obtenir un retour et l'afficher dans la console

L'utilisateur doit pouvoir :
- à un invité de commande ">", taper une commande get, set, status, info
- entrer des paramètres derriere la commande
- lire le retour de la commande
- naviger dans l'historique avec les flèches clavier vers le haut et vers le bas
- Un fois la commande exécutée, on retourne à l'invité de commande ">"

## 2. Utilisateurs concernés 
- un développeur du programme pour home cockpit
- un amateur installant un home cokpit

## 3. Environnement technique 

- Langage : Python 3.11 ou supérieur 
- Interface graphique : tkiner
- Stockage : fichiers JSON locaux 
- Système cible : Windows 11 
- Encodage : UTF-8 

## 4. Périmètre 
- Cette spécification est celle du client
- Une autre spécification sera faite pour la partie serveur 

## 5. Définition des commandes 
- GET ou get: 
    . fomat: get <nom variables> 
- SET ou set: 
    . fomat: set <nom variables> <valeur>     
    . valeur est un entier ou un flottant
- STATUS ou status ou sta:
    . format: sta 

- INFO ou info:
    . format: info 

- CONNECT ou CON ou connect ou con
    . format: con <serveur ip>
    . se connect en udp sur le serveur <serveur ip>


## 6. Variables  

- Le nom des variables est stockés dans un fichier src\utils\simvar.ini
- Chaque ligne défini un variable (simvar) et son identifiant binaire (simvar index ou SID )

[ALTITUDE]  =   [1]
[SPEED]     =   [2]
[VARIO]     =   [3]
[GEAR]      =   [4]

## 7. Trame d'échange
- lorsque l'utilisateur tape sur la touche "ENTER"
    . La ligne est parsée
    . Le commande est détectée
    . En fonction du format de la commande, les paramètres sont lu
    . Une trame est construite avec le format $$<commande>:<simvar index>:<paramètre>$$
    . La trame est envoyé au serveur 


## 8. Contraintes de développement 
- Utiliser les API standard de python
- Stocker l'ip du serveur dans un fichier src\utils\config.ini
- Utiliser le protocope UDP pour échanger avec le serveur
- Un mode test permet de tester le programme sans serveur
- Un controle de la présente du serveur est faite au lancement du programme
- Lorsque le serveur n'est pas accessible, on passe automatiquement en mode test --> une information de mode doit être visible
- En mode simulation, le détail du parsing est affiché
- Un paramètre dans config.ini permet d'activer les logs
- Un fichier log est généré avec le détail des différents traitements: skt_client.log
- Commande de lancement: cmd_sender.bat


## 9. Organisation du code

src/ 

├── main.py 
├── commands.py
├── console.py
├── main_window.py 
├──config.ini
├──simvars.ini
├──client.log




