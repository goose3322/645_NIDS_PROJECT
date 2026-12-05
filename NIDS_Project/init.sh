#This file initializes the project and installs necessary python packages

#add the local bin directory to the PATH environment variable
echo 'export PATH="/home/student/.local/bin:$PATH"' >> ~/.bashrc && source ~/.bashrc


sudo apt update
sudo apt install -y tcpdump libpcap-dev

sudo apt install python3-scapy

#init db
sudo python3 -m database.database