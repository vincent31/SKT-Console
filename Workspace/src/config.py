import configparser

def get_config():
    config = configparser.ConfigParser()
    config.read('src/utils/config.ini')
    return dict(config['DEFAULT'])