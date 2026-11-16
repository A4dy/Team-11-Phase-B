CREATE DATABASE IF NOT EXISTS PetMatchDB;
USE PetMatchDB;

SET FOREIGN_KEY_CHECKS = 0;
DROP TABLE IF EXISTS Request_Pet;
DROP TABLE IF EXISTS Customer_Requests;
DROP TABLE IF EXISTS Availability_Window;
DROP TABLE IF EXISTS Pet;
DROP TABLE IF EXISTS Sitter_Account;
DROP TABLE IF EXISTS Customer_Account;
DROP TABLE IF EXISTS Account;
SET FOREIGN_KEY_CHECKS = 1;

CREATE TABLE Account (
    Account_ID INT NOT NULL AUTO_INCREMENT,
    Username VARCHAR(50) NOT NULL,
    Password_Hash VARCHAR(255) NOT NULL,
    Fname VARCHAR(50) NOT NULL,
    Lname VARCHAR(50) NOT NULL,
    Address VARCHAR(255) NOT NULL,
    Phone_Number VARCHAR(20) NOT NULL,
    Account_Type VARCHAR(10) NOT NULL,
    CONSTRAINT PK_Account PRIMARY KEY (Account_ID),
    CONSTRAINT UQ_Account_Username UNIQUE (Username),
    CONSTRAINT CHK_Account_Type CHECK (Account_Type IN ('Customer', 'Sitter'))
);

CREATE TABLE Customer_Account (
    Customer_Account_ID INT NOT NULL,
    CONSTRAINT PK_Customer_Account PRIMARY KEY (Customer_Account_ID),
    CONSTRAINT FK_Customer_Account_Account FOREIGN KEY (Customer_Account_ID)
        REFERENCES Account(Account_ID) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE Sitter_Account (
    Sitter_Account_ID INT NOT NULL,
    Star_Rating DECIMAL(2,1) DEFAULT 0.0,
    CONSTRAINT PK_Sitter_Account PRIMARY KEY (Sitter_Account_ID),
    CONSTRAINT FK_Sitter_Account_Account FOREIGN KEY (Sitter_Account_ID)
        REFERENCES Account(Account_ID) ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT CHK_Sitter_Rating CHECK
        (Star_Rating IS NULL OR (Star_Rating >= 0.0 AND Star_Rating <= 5.0))
);

CREATE TABLE Pet (
    Customer_ID INT NOT NULL,
    Pet_Name VARCHAR(50) NOT NULL,
    Pet_Age INT NOT NULL,
    Pet_Breed VARCHAR(75) NOT NULL,
    Pet_Notes VARCHAR(500) DEFAULT NULL,
    CONSTRAINT PK_Pet PRIMARY KEY (Customer_ID, Pet_Name),
    CONSTRAINT FK_Pet_Customer FOREIGN KEY (Customer_ID)
        REFERENCES Customer_Account(Customer_Account_ID)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT CHK_Pet_Age CHECK (Pet_Age >= 0)
);

CREATE TABLE Availability_Window (
    Sitter_ID INT NOT NULL,
    Date DATE NOT NULL,
    Start_Time TIME NOT NULL,
    End_Time TIME NOT NULL,
    CONSTRAINT PK_Availability_Window PRIMARY KEY (Sitter_ID, Date, Start_Time),
    CONSTRAINT FK_Availability_Sitter FOREIGN KEY (Sitter_ID)
        REFERENCES Sitter_Account(Sitter_Account_ID)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT CHK_Availability_Times CHECK (End_Time > Start_Time)
);

CREATE TABLE Customer_Requests (
    Request_ID INT NOT NULL AUTO_INCREMENT,
    Customer_ID INT NOT NULL,
    Sitter_ID INT NOT NULL,
    Start_Time TIME NOT NULL,
    End_Time TIME NOT NULL,
    Date_Requested DATE NOT NULL,
    Task_Notes VARCHAR(500) DEFAULT NULL,
    Status VARCHAR(12) NOT NULL DEFAULT 'Pending',
    Cost DECIMAL(5,2) NOT NULL,
    CONSTRAINT PK_Customer_Requests PRIMARY KEY (Request_ID),
    CONSTRAINT UQ_Request_Customer UNIQUE (Request_ID, Customer_ID),
    CONSTRAINT FK_Request_Customer FOREIGN KEY (Customer_ID)
        REFERENCES Customer_Account(Customer_Account_ID)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT FK_Request_Sitter FOREIGN KEY (Sitter_ID)
        REFERENCES Sitter_Account(Sitter_Account_ID)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    CONSTRAINT CHK_Request_Times CHECK (End_Time > Start_Time),
    CONSTRAINT CHK_Request_Status CHECK
        (Status IN ('Pending', 'Accepted', 'Declined', 'Completed', 'Cancelled')),
    CONSTRAINT CHK_Request_Cost CHECK (Cost >= 0.00)
);

CREATE TABLE Request_Pet (
    Request_ID INT NOT NULL,
    Customer_ID INT NOT NULL,
    Pet_Name VARCHAR(50) NOT NULL,
    CONSTRAINT PK_Request_Pet PRIMARY KEY (Request_ID, Customer_ID, Pet_Name),
    CONSTRAINT FK_Request_Pet_Request FOREIGN KEY (Request_ID, Customer_ID)
        REFERENCES Customer_Requests(Request_ID, Customer_ID)
        ON DELETE CASCADE ON UPDATE CASCADE,
    CONSTRAINT FK_Request_Pet_Pet FOREIGN KEY (Customer_ID, Pet_Name)
        REFERENCES Pet(Customer_ID, Pet_Name)
        ON DELETE RESTRICT ON UPDATE CASCADE
);