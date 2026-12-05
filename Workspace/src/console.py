import readline

def run_console(parse_command, execute_command, simvars):
    while True:
        try:
            command = input('> ')
            cmd, params = parse_command(command)
            if cmd:
                execute_command(cmd, simvars, params)
            else:
                print("Invalid command. Type 'help' for a list of commands.")
        except EOFError:
            print("\nExiting...")
            break