CREATE DATABASE DW_Superstore;
GO

USE DW_Superstore;
GO

CREATE TABLE DIM_Tiempo (
    DateID INT PRIMARY KEY,          -- Ej: 20240315
    OrderDate DATE NOT NULL,
    [Year] INT NOT NULL,
    [Quarter] CHAR(2) NOT NULL,      -- Q1, Q2, Q3, Q4
    [Month] INT NOT NULL,
    [MonthName] VARCHAR(15),
    [Day] INT NOT NULL
);

CREATE TABLE DIM_Producto (
    ProductID NVARCHAR(50) PRIMARY KEY,
    ProductName NVARCHAR(255),
    Category NVARCHAR(100),
    SubCategory NVARCHAR(100)
);

CREATE TABLE DIM_Cliente (
    CustomerID NVARCHAR(50) PRIMARY KEY,
    CustomerName NVARCHAR(255),
    Segment NVARCHAR(100)
);

CREATE TABLE DIM_Region (
    RegionID INT IDENTITY(1,1) PRIMARY KEY,
    Country NVARCHAR(100),
    State NVARCHAR(100),
    City NVARCHAR(100),
    PostalCode NVARCHAR(20),
    Region NVARCHAR(100)
);

CREATE TABLE FACT_Ventas (
    RowID INT PRIMARY KEY,
    OrderID NVARCHAR(50),
    DateID INT FOREIGN KEY REFERENCES DIM_Tiempo(DateID),
    ProductID NVARCHAR(50) FOREIGN KEY REFERENCES DIM_Producto(ProductID),
    CustomerID NVARCHAR(50) FOREIGN KEY REFERENCES DIM_Cliente(CustomerID),
    RegionID INT FOREIGN KEY REFERENCES DIM_Region(RegionID),
    Sales DECIMAL(18,2),
    Quantity INT,
    Discount DECIMAL(5,2),
    Profit DECIMAL(18,2)
);

CREATE VIEW VW_VentasResumen AS
SELECT 
    F.RowID,
    T.[Year],
    T.[MonthName],
    P.Category,
    P.SubCategory,
    C.Segment,
    R.Region,
    F.Sales,
    F.Quantity,
    F.Discount,
    F.Profit
FROM FACT_Ventas F
JOIN DIM_Tiempo T ON F.DateID = T.DateID
JOIN DIM_Producto P ON F.ProductID = P.ProductID
JOIN DIM_Cliente C ON F.CustomerID = C.CustomerID
JOIN DIM_Region R ON F.RegionID = R.RegionID;

select * from VW_VentasResumen;
