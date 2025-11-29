"""
Author:             Rosa Knowles
Date Created:       11/29/2025
Date Last Edited:   11/29/2025
Description: 
    Cleanup script for old drivers on Windows.
"""

import subprocess
import sys

# https://windowsforum.com/threads/the-ultimate-guide-to-removing-old-hidden-device-drivers-in-windows-11.360680/
# i'm personally using this to delete Intel and HP drivers since I don't need them anymore :)

if __name__ == "__main__":
    # exit program if args aren't provided
    if len(sys.argv) < 2:
        print("No arguments provided.")
        quit()

    # get list of provided args and convert them to lowercase 
    user_args = [x.lower() for x in sys.argv[1:]]


    # get each line of the output that describes each driver that is currently installed on the machine
    drivers_str = subprocess.check_output(["pnputil", "/enum-drivers"], text=True).splitlines()
    # list of dictionaries that describe each driver 
    drivers_list = []

    current_element = {}

    # parse `drivers_str` into `drivers_list`
    for line in drivers_str:
        if ':' in line:
            # split line into key/value pair, and strip any whitespace
            parsed_line = line.split(':')
            # ideally, should only have 2 elements in the parsed line, so we can just do this instead of a loop to iterate over the parsed line 
            parsed_line[0] = parsed_line[0].strip()
            parsed_line[1] = parsed_line[1].strip()

            # add key/value pair to `current_element`
            current_element[parsed_line[0]] = parsed_line[1]
        else:
            drivers_list.append(current_element)
            current_element = {}


    # mark drivers for cleanup, based on the provider names given in the user args
    marked_drivers = []
    for driver in drivers_list:
        for provider in user_args:
            try:
                if provider in driver["Provider Name"].lower():
                    marked_drivers.append(driver)
            except:
                pass

    # record marked drivers 
    marked_drivers_str = "---Marked Drivers---\n\n"
    for driver in marked_drivers:
        for k,v in driver.items():
            marked_drivers_str += f"{k}: {v}\n"
        # newline
        marked_drivers_str += "\n"

    print(marked_drivers_str)

    # generate deletion commands, but don't run them!!! that's scary and probably dangerous
    deletion_commands = "---Deletion Commands---\n\n"
    for driver in marked_drivers:
        published_name = driver["Published Name"]
        deletion_commands += f"pnputil /delete-driver {published_name} /uninstall\n"

    print(deletion_commands)

    # write output to files
    with open("marked_drivers.txt", "w") as f:
        f.write(marked_drivers_str)

    with open("deletion_commands.txt", "w") as f:
        f.write(deletion_commands)