import json
import socket
import threading
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.asymmetric import dh, padding
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives import serialization
from model.classifier import Classifier
from database.databaseHandler import DatabaseHandler
import logging
logger = logging.getLogger(__name__)

class Server:
    def __init__(self,port):
        self.server=socket.socket()
        self.server.bind(('0.0.0.0',port))
        self.server.listen(10)
        self.WaitingForConnections()

    def WaitingForConnections(self):
        while True:
            client,addr=self.server.accept()
            logger.info("New Client Connected: " + str(client))
            threading.Thread(target=self.ManageConnection,args=(client,)).start()


    def ManageConnection(self,client):
        try:
            key=self.generate_key() #get Fernet symetric key
            #make secure RSA connection to send symetric key
            self.secure_connection(key,client)
            cipher_suite = Fernet(key)
            self.server_logic(client=client, cipher_suite=cipher_suite)
           
        except Exception as e:
            logger.error(repr(e))
           

    def server_logic(self,client,cipher_suite): #here you can write the server logic and protocol
        databaseHandler = DatabaseHandler(False)
        classifier = Classifier()
        username = ""
        while True:
            logger.info("Waiting for data")
            data = client.recv(1024).decode()
            logger.info("Received data")
            data = cipher_suite.decrypt(data).decode()
            logger.info("Data is:")
            data = data.split('\n')
            logger.info(data)
            if data[0] == "IZI":
                logger.info("Valid Data")
                match data[1]:
                    case '100':
                        # Attempt to login
                        logger.info(f"Validating user: {data[2]}")
                        if databaseHandler.validate_username_password(data[2], data[3]) == True:
                            #Attempt Succesful
                            data_to_send = "IZI\n101"
                            username = data[2]
                        else:
                            #Attempt Unsuccesful
                            logger.info("Validation not succesful")
                            data_to_send = "IZI\n103"
                        self.send_data(data=data_to_send, client=client, cipher_suite=cipher_suite)
                    case '150':
                        # Check if username available for registration
                        if databaseHandler.check_username_exists(data[2]):
                            #Username not available
                            data_to_send = "IZI\n153"
                        else:
                            #Username available
                            username = data[2]
                            data_to_send = "IZI\n151"
                        self.send_data(data=data_to_send, client=client, cipher_suite=cipher_suite)
                    case '160':
                        # Creating new account
                        databaseHandler.add_client(username=username, password=data[2])
                        data_to_send = "IZI\n161"
                        self.send_data(data=data_to_send, client=client, cipher_suite=cipher_suite)
                    case '200':
                        # Request boards
                        logger.info("logging boards....")
                        boards = databaseHandler.get_user_boards(username=username, to_json=True)
                        if boards != 'None':
                            logger.info("logging cards....")
                            cards = databaseHandler.get_user_cards(username=username)
                            categories = databaseHandler.get_board_categories(username=username)
                            logger.info("logging categories")
                            logger.info("sending")
                            data_to_send = "IZI\n201\n" + str(boards) + "\n" + str(cards) + str(categories)
                        else:
                            data_to_send = "IZI\n201\n" + str(boards)
                        logger.info(data_to_send)
                        self.send_data(data=data_to_send, client=client, cipher_suite=cipher_suite)
                    case '202':
                        #Request to get all users of board
                        logger.info("logging users...")
                        users = databaseHandler.get_board_users(data[2])
                        self.send_data(data="IZI\n203\n" + users, client=client, cipher_suite=cipher_suite)
                    case '210':
                        #Request to create new board
                        id = databaseHandler.create_board(username=username, title=data[2])
                        data_to_send = f"IZI\n211\n{str(id)}"
                        self.send_data(data=data_to_send, client=client, cipher_suite=cipher_suite)
                    case '212':
                        #Request to delete board
                        databaseHandler.delete_board(username=username, id=data[2])
                        data_to_send = f"IZI\n213"
                        self.send_data(data=data_to_send, client=client, cipher_suite=cipher_suite)
                    case '220':
                        #Request to create new card
                        card = json.loads(data[2])
                        databaseHandler.create_card(title=card['title'], text=card['description'], board_id=card['board_id'], due_date=card['due_date'], username=card['assigned_to'], category=card['category'])
                        self.send_data(data="IZI\n221", client=client, cipher_suite=cipher_suite)
                    case '222':
                        #Request to update existing card
                        card = json.loads(data[4])
                        databaseHandler.update_card(board_id=data[3], title=data[2], changeTitle=card['title'], changeText=card['description'], changeUser=card['assigned_to'], changeDueAt=card['due_date'], changeCategory=card['category'])
                        self.send_data(data="IZI\n223", client=client, cipher_suite=cipher_suite)
                    case '224':
                        #Request to delete card
                        card = json.loads(data[2])
                        databaseHandler.delete_card(board_id=card['board_id'], card_title=card['title'])
                        self.send_data(data="IZI\n225", client=client, cipher_suite=cipher_suite)
                    case '230':
                        #Request to create category
                        category = json.loads(data[2])
                        databaseHandler.create_category(title=category['title'], board_id=category['board_id'])
                        self.send_data(data="IZI\n231", client=client, cipher_suite=cipher_suite)
                    case '232':
                        #Request to edit category
                        category = json.loads(data[3])
                        databaseHandler.update_category(changeTitle=data[2], title=category['title'], board_id=category['board_id'])
                        self.send_data(data="IZI\n233", client=client, cipher_suite=cipher_suite)
                    case '234':
                        #Request to delete category
                        category = json.loads(data[2])
                        databaseHandler.delete_category(title=category['title'], board_id=category['board_id'])
                        self.send_data(data="IZI\n235", client=client, cipher_suite=cipher_suite)
                    case '240':
                        #Request for ai response
                        c = classifier.process_command(data[3])
                        if c.get('category') is None:
                            self.send_data("IZI\n243", client=client, cipher_suite=cipher_suite)                
                        elif c.get('category') == "create":
                            c.pop('category')
                            c.pop('new_title')
                            c["board_id"] = data[2]
                            c["category"] = ""
                            c["assigned_to"] = ""
                            databaseHandler.create_card(title=c.get('title'), text=c.get('description'), board_id=data[2], username=username)
                            self.send_data("IZI\n241\n" + "create" + "\n" + json.dumps(c), client=client, cipher_suite=cipher_suite)
                        elif c.get('category') == "edit":
                            c.pop('category')
                            try:
                                databaseHandler.update_card(board_id=data[2], title=c.get('title'), changeTitle=c.get('new_title'), changeText=c.get('description'))
                            except Exception as e:
                                logger.error(repr(e))
                            self.send_data("IZI\n241\n" + "edit" + "\n" + json.dumps(c), client=client, cipher_suite=cipher_suite)
                        elif c.get('category') == "delete":
                            try:
                                databaseHandler.delete_card(board_id=data[2], card_title=c.get('title'))
                            except:
                                logger.error(repr(e))
                            self.send_data("IZI\n241\n" + "delete" + "\n" + c.get('title'), client=client, cipher_suite=cipher_suite)
                    case '250':
                        #Request to add user to board
                        d = json.loads(data[2])
                        if databaseHandler.check_username_exists(username=d["user"]):
                            databaseHandler.add_client_to_board(board_id=d["board_id"], username=d["user"])
                            self.send_data("IZI\n251", client=client, cipher_suite=cipher_suite)
                        else:
                            self.send_data("IZI\n253", client=client, cipher_suite=cipher_suite)
                    case '254':
                        #Request to remove user from board
                        d = json.loads(data[2])
                        databaseHandler.remove_client_from_board(board_id=d["board_id"], username=d["user"])
                        self.send_data("IZI\n255", client=client, cipher_suite=cipher_suite)


                        
                        
                    case _:
                        logger.info("No matching request")


                        
            
            else:
                client.send("Not Recognized")


    def send_data(self, data, client, cipher_suite):
            encoded_data = cipher_suite.encrypt(data.encode())
            client.send(encoded_data)

        
    def generate_key(self):
        return Fernet.generate_key()
    
    def encrypt_key_with_rsa(self,key, public_key):
        encrypted_key = public_key.encrypt(
            key,
            padding.OAEP(
                mgf=padding.MGF1(algorithm=hashes.SHA256()),
                algorithm=hashes.SHA256(),
                label=None
            )
        )
        return encrypted_key
    
    #the method gets public key from the client, encrypts symetric key with it and sends it
    def secure_connection(self,key,client):
        client_public_key_bytes=client.recv(1024)
        client_public_key = serialization.load_pem_public_key(
            client_public_key_bytes,
            backend=default_backend()
        )
        encrypted_key = self.encrypt_key_with_rsa(key, client_public_key)
        
        client.send(encrypted_key)