import configparser

def load_simvars():
    config = configparser.ConfigParser()
    config.read('src/utils/simvars.ini')
    simvars = {}
    for section in config.sections():
        for key, value in config.items(section):
            simvars[key.upper()] = int(value)
            print(f"Loaded {key}: {value}")
    return simvars

def main():
    simvars = load_simvars()
    print("Loaded simulation variables:")
    for key, value in simvars.items():
        print(f"{key}: {value}")

if __name__ == "__main__":
    main()