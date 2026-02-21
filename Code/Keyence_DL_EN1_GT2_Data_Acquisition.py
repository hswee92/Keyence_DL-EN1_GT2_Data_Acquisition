# import libraries
import os
import sys
import dotenv
import csv
import time
import datetime
from pathlib import Path
from lib_ContextLogger import ContextLogger
from lib_TCPIP_Socket import TCPIP_Socket_Connection

# -----------------------------------------------------------------------------------
# Config
# -----------------------------------------------------------------------------------
measurement_ip = "192.168.200.60"   # IP address of the measurement robot
measurement_port = 64000            # Port number of the measurement robot
folder_name = "Data"                # folder to save CSV files in
csv_header = ["Date","Time","Command","Instance ID","Data Number","Data"]  # header for CSV file
file_prefix = "Keyence_GT2_Measurement"  # prefix for log and CSV files
log_level = "DEBUG"                 # logging level for console and file (DEBUG, INFO, WARNING, ERROR, CRITICAL)


# -----------------------------------------------------------------------------------
# Description for DL GT2 commands
# -----------------------------------------------------------------------------------
# list of frequently used commands in DL-EN1 with GT2
# compulsory to add '\r\n' at the end of each command

# SR,ID,Data_Number -> Read specified device data (example: SR,15,038)
# FR,ID,Data_Number -> Read specified device decimal place (example: FR,15,037)

gt2_command = {
    "comm_unit_status": ["SR","00","000"],      # Get communication unit status
    "probe1_read_raw": ["SR","01","038"],       # Get raw value of amplifier
    "probe1_read_decimal": ["FR","01","037"],   # Get decimal place of amplifier
}
    

# -----------------------------------------------------------------------------------
# Function to save data to CSV
# -----------------------------------------------------------------------------------
def save_to_csv(data: str, 
                file_dir: Path, 
                file_name: str, 
                header_list: list, 
                logger: ContextLogger, 
                with_date: bool = True) -> None:
    """
    Save data to a CSV file.

    Parameters:
    - data: Data to save.
    - file_path: The Path to the CSV file where data will be appended.
    - logger: ContextLogger instance for logging.
    """
    # construct file path, with or without date
    if with_date:
        date_suffix = datetime.datetime.now().strftime("%Y%m%d")  # Get current date and time
        file_path = file_dir / f"{file_name}_{date_suffix}.csv"
    else:
        file_path = file_dir / f"{file_name}.csv"

    # create file and header, if doesnt exist
    if not file_path.exists():
        with open(file_path, mode="w", newline="") as file:
            writer = csv.writer(file)
            header = header_list
            writer.writerow(header)  # header
            logger.info2("Data", f"Created new CSV file at \"{file_path}\".")
    
    # write 
    try:
        with open(file_path, 'a') as f:
            f.write(f"{data}\n")
        logger.info2("Data", f"{data} saved to \"{file_path}\".")
    except Exception as e:
        logger.error2("Data", f"Failed to save data: {e}.")


def main():
     # Get location of current .py or .exe file
    code_dir = Path(__file__).resolve().parent  
    main_dir = code_dir.parent

    # -----------------------------------------------------------------------------------
    # Initialize Main Context Logger 
    # -----------------------------------------------------------------------------------
    # create logs directory
    logs_dir = main_dir / "Logs"
    logs_dir.mkdir(parents=True, exist_ok=True)

    # Instantiate the ContextLogger implementation with daily rotation
    main_logger = ContextLogger(name=file_prefix, log_dir=str(logs_dir), context="Main",
                                console_log_level=log_level, file_log_level=log_level)
    main_logger.info2("Initialize", "Main logger initialized.")
    main_logger.info2("Initialize", f"Log files saved in \"{logs_dir}\".")


    # -----------------------------------------------------------------------------------
    # Initialize File Storage Directory
    # -----------------------------------------------------------------------------------
    main_logger.info2("Initialize", "Initializing data storage...")

    # get env variable 
    file_dir = main_dir / folder_name

    if not file_dir.exists():
        # create data directory
        file_dir.mkdir(parents=True, exist_ok=True)
        main_logger.info2("Initialize", f"\"{file_dir}\" directory created.")
    else: 
        main_logger.info2("Initialize", f"\"{file_dir}\" directory exists.")


    # -----------------------------------------------------------------------------------
    # Initialize TCP Class Instance
    # -----------------------------------------------------------------------------------
    main_logger.info2("Initialize", "Creating TCP/IP socket connections...") 
    
    # create instance
    measurement_socket = TCPIP_Socket_Connection(measurement_ip, measurement_port, main_logger, "measurement_socket")

    # get decimal place of measurement device
    dp_command = gt2_command["probe1_read_decimal"]
    dp_reply = measurement_socket.send_recv_csv(dp_command)
    main_logger.debug2("Initialize", f"Received data: {dp_reply}.")
    if dp_reply[0] == "ER":
        main_logger.error2("Initialize", f"Failed to get measurement device decimal place: {dp_reply}.")
        return
    else:
        decimal_place = int(dp_reply[3])
        main_logger.info2("Initialize", f"Measurement device decimal place: {decimal_place}.")

    main_logger.info2("Data", "Starting data polling...")
    while True:
            # Format date: DD/MM/YYYY time: HH:MM:SS
            str_date = datetime.datetime.now().strftime("%d/%m/%Y")
            str_time = datetime.datetime.now().strftime("%H:%M:%S") 

            # send measurement command
            meas_command = gt2_command["probe1_read_raw"]
            meas_reply = measurement_socket.send_recv_csv(meas_command)
            main_logger.debug2("Loop", f"Received data: {meas_reply}.")

            if meas_reply[0] == "ER":
                main_logger.error2("Loop", f"Failed to get measurement data: {meas_reply}.")
                return
            else:
                meas_mm = round(int(meas_reply[3]) / (10 ** decimal_place), decimal_place)
                main_logger.info2("Loop", f"Measurement data (mm): {meas_mm}.")

            # Append to CSV
            main_logger.debug2("TCPIP", f"{str_date}, {str_time}, {meas_reply[0]}, {meas_reply[1]}, {meas_reply[2]}, {meas_reply[3]}")    
            data = f"{str_date}, {str_time}, {meas_reply[0]}, {meas_reply[1]}, {meas_reply[2]}, {meas_reply[3]}"
            save_to_csv(data=data, file_dir=file_dir, file_name=file_prefix, header_list=csv_header, logger=main_logger, with_date=True)
            time.sleep(1)


if __name__ == "__main__":
    main()