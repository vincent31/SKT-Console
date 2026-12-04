import configparser

# Créer un objet ConfigParser
config = configparser.ConfigParser()

# Lire le fichier de configuration
config.read('src/config.ini')

# Récupérer les valeurs de host et port
host = config['DEFAULT']['host']
port = config['DEFAULT']['port']

# Définition du main
if __name__ == '__main__':
    print(f"Host: {host}")
    print(f"Port: {port}")