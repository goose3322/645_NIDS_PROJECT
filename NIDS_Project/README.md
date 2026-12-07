# CS 645 Final Project
Eric Carter and Mary Maxwell

## How to run
1. Clone this repository to the target host
2. Go to the root of the git project and run the init script 

    ```bash init.sh```
3. Open 3 terminals.
4. In the first terminal we will start the NIDS engine.
    - Ensure you're in the root directory
    - run ```sudo python3 main.py```
    - The engine should start up, any alerts will be written to the console as well as the db
5. In the second terminal we will start the backend server
    - Ensure you're in the root directory
    - run ```python -m dashboard.backend.app```
    - The backend flask service should start, it will write api requests to the console
6. In the third terminal we will start the frontend application (the dashboard)
    - Navigate from the root directory to: 
    ```dashboard/frontend/nids-dashboard```
    - run ```npm run dev```
    - The hosted URL should be displayed, you can copy it or ctrl+click it to open it in a browser.
7. With these 3 services the service is fully running, we can then attack the server with:
    - ICMP sweeps
    - Port Scans
    - Syn Floods