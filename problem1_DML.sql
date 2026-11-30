USE company;

-- employees first, with Dno and super_ssn empty (they point to rows that do not exist yet)
INSERT INTO EMPLOYEE (ssn, fname, lname, bdate, address, gender, salary, Dno) VALUES
('123456789', 'Ahmed', 'Hassan', '1985-03-12', '12 Fouad St, Alexandria', 'M', 12000.00, NULL),
('987654321', 'Sara', 'Mostafa', '1990-07-25', '5 Tahrir Sq, Cairo', 'F', 9500.00, NULL),
('456789123', 'Omar', 'Khaled', '1988-11-02', '30 Pyramids Rd, Giza', 'M', 8200.50, NULL),
('321654987', 'Mona', 'Adel', '1992-01-18', '8 Corniche, Alexandria', 'F', 7000.00, NULL),
('654987321', 'Youssef', 'Nabil', '1983-09-30', '21 El Gomhoria St, Mansoura', 'M', 15000.00, NULL),
('444555666', 'Tarek', 'Ali', '1994-05-09', '14 Smouha, Alexandria', 'M', 5200.00, NULL),
('222333444', 'Karim', 'Fathy', '1998-12-20', '3 Stanley, Alexandria', 'M', 2800.00, NULL),
('333444555', 'Laila', 'Ramy', '1991-08-14', '9 Maadi St, Cairo', 'F', 4500.00, NULL);

INSERT INTO DEPARTMENT (Dnumber, Dname, mgr_ssn, mgr_start_date) VALUES
(1, 'Engineering', '123456789', '2018-01-01'),
(2, 'Marketing', '987654321', '2020-06-15'),
(3, 'Finance', '654987321', '2019-09-01'),
(4, 'HR', '333444555', '2022-03-01'),
(5, 'Research', NULL, NULL);

UPDATE EMPLOYEE SET Dno = 1 WHERE ssn IN ('123456789', '456789123', '444555666');
UPDATE EMPLOYEE SET Dno = 2 WHERE ssn IN ('987654321', '321654987');
UPDATE EMPLOYEE SET Dno = 3 WHERE ssn = '654987321';
UPDATE EMPLOYEE SET Dno = 4 WHERE ssn IN ('222333444', '333444555');

-- supervisors (Youssef has no supervisor)
UPDATE EMPLOYEE SET super_ssn = '654987321' WHERE ssn IN ('123456789', '333444555');
UPDATE EMPLOYEE SET super_ssn = '123456789' WHERE ssn IN ('456789123', '987654321', '444555666');
UPDATE EMPLOYEE SET super_ssn = '987654321' WHERE ssn = '321654987';
UPDATE EMPLOYEE SET super_ssn = '333444555' WHERE ssn = '222333444';

INSERT INTO PROJECT (Pnumber, Pname, Plocation, Dno) VALUES
(10, 'Website Redesign', 'Alexandria', 1),
(20, 'Ad Campaign', 'Cairo', 2),
(30, 'Budget Audit', 'Giza', 3),
(40, 'Mobile App', 'Alexandria', 1),
(50, 'Staff Training', 'Cairo', 2);

INSERT INTO WORKS_ON (essn, Pno, hours) VALUES
('123456789', 10, 20.0),
('123456789', 20, 5.0),
('456789123', 10, 15.5),
('456789123', 40, 24.5),
('987654321', 20, 30.0),
('321654987', 20, 12.0),
('321654987', 40, 8.0),
('654987321', 30, 25.0),
('444555666', 40, 10.0);

INSERT INTO DEPENDENT (essn, dependent_name, gender, bdate, relationship) VALUES
('123456789', 'Adel', 'M', '2015-04-10', 'Son'),
('123456789', 'Salma', 'F', '2018-09-21', 'Daughter'),
('987654321', 'Yara', 'F', '2020-02-14', 'Daughter'),
('654987321', 'Hassan', 'M', '2012-11-05', 'Son');
