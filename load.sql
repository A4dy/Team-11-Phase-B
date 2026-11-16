USE PetMatchDB;

LOAD DATA LOCAL INFILE 'Account.csv'
INTO TABLE Account
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
    Account_ID,
    Username,
    Password_Hash,
    Fname,
    Lname,
    Address,
    Phone_Number,
    Account_Type
);

LOAD DATA LOCAL INFILE 'Customer_Account.csv'
INTO TABLE Customer_Account
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
    Customer_Account_ID
);

LOAD DATA LOCAL INFILE 'Sitter_Account.csv'
INTO TABLE Sitter_Account
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
    Sitter_Account_ID,
    Star_Rating
);

LOAD DATA LOCAL INFILE 'Pet.csv'
INTO TABLE Pet
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
    Customer_ID,
    Pet_Name,
    Pet_Age,
    Pet_Breed,
    Pet_Notes
);

LOAD DATA LOCAL INFILE 'Availability_Window.csv'
INTO TABLE Availability_Window
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
    Sitter_ID,
    `Date`,
    Start_Time,
    End_Time
);

LOAD DATA LOCAL INFILE 'Customer_Requests.csv'
INTO TABLE Customer_Requests
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
    Request_ID,
    Customer_ID,
    Sitter_ID,
    Start_Time,
    End_Time,
    Date_Requested,
    Task_Notes,
    Status,
    Cost
);

LOAD DATA LOCAL INFILE 'Request_Pet.csv'
INTO TABLE Request_Pet
FIELDS TERMINATED BY ','
OPTIONALLY ENCLOSED BY '"'
LINES TERMINATED BY '\n'
IGNORE 1 ROWS
(
    Request_ID,
    Customer_ID,
    Pet_Name
);
