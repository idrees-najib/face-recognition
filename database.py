import sqlite3
from tkinter import messagebox

def create_tables():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()

    # Criminal Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Criminals (
            CriminalID INTEGER PRIMARY KEY,
            FullName TEXT,
            DateOfBirth TEXT,
            Age INTEGER,
            Gender TEXT,
            Nationality TEXT,
            IdentificationNumber TEXT UNIQUE,
            LastKnownAddress TEXT,
            Photo BLOB
        )
    ''')

    # Criminal Record Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS CriminalRecord (
            RecordID INTEGER PRIMARY KEY,
            CrimeType TEXT,
            DateOfCrime TEXT,
            CrimeLocation TEXT,
            SecurityZone TEXT,
            ConvictionStatus TEXT,
            SentenceDuration TEXT,
            BailAmount INTEGER,
            CaseNumber TEXT UNIQUE,
            CriminalID INTEGER,
            FOREIGN KEY (CriminalID) REFERENCES Criminals (CriminalID)
        )
    ''')

    # Biometric Data Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS BiometricData (
            BiometricID INTEGER PRIMARY KEY,
            FacialImage BLOB,
            FingerprintData BLOB,
            DNAData BLOB,
            FaceEncoding BLOB,
            CriminalID INTEGER,
            FOREIGN KEY (CriminalID) REFERENCES Criminals (CriminalID)
        )
    ''')

    # Contact Information Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ContactInformation (
            ContactID INTEGER PRIMARY KEY,
            PhoneNumber TEXT,
            EmailAddress TEXT,
            FaceBook TEXT,
            CurrentAddress TEXT,
            PreviousAddresses TEXT,
            CriminalID INTEGER,
            FOREIGN KEY (CriminalID) REFERENCES Criminals (CriminalID)
        )
    ''')

    # Associations Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Associations (
            AssociationID INTEGER PRIMARY KEY,
            KnownAssociate TEXT,
            CriminalGroup TEXT,
            CriminalID INTEGER,
            FOREIGN KEY (CriminalID) REFERENCES Criminals (CriminalID)
        )
    ''')

    # Case Details Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS CaseDetails (
            CaseID INTEGER PRIMARY KEY,
            CaseNumber TEXT UNIQUE,
            CourtName TEXT,
            SentenceDuration TEXT,
            AppealStatus TEXT,
            CriminalID INTEGER,
            FOREIGN KEY (CriminalID) REFERENCES Criminals (CriminalID)
        )
    ''')

    # Health Report Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS HealthReport (
            HealthReportID INTEGER PRIMARY KEY,
            DateOfReport TEXT,
            MedicalConditions TEXT,
            MentalHealthStatus TEXT,
            PhysicalInjuries TEXT,
            Medications TEXT,
            DoctorName TEXT,
            HospitalName TEXT,
            CriminalID INTEGER,
            FOREIGN KEY (CriminalID) REFERENCES Criminals (CriminalID)
        )
    ''')

    # Guarantor Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Guarantor (
            GuarantorID INTEGER PRIMARY KEY,
            GuarantorFullName TEXT,
            RelationshipToCriminal TEXT,
            GuarantorContactNumber TEXT,
            GuarantorEmail TEXT,
            GuarantorAddress TEXT,
            IdentificationNumber TEXT UNIQUE,
            GuarantorOccupation TEXT,
            PaperworkDetails TEXT,
            CriminalID INTEGER,
            PaperworkFiles BLOB,
            FOREIGN KEY (CriminalID) REFERENCES Criminals (CriminalID)
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Users (
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            UserName TEXT UNIQUE NOT NULL,
            Password TEXT NOT NULL
    )''')

    conn.commit()
    conn.close()

def register_user(username, password):
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO Users (username, password) VALUES (?, ?)", (username, password))
        conn.commit()
    except sqlite3.IntegrityError:
        return False  # Username already exists
    finally:
        conn.close()
    return True

#register_user(username="Idrees", password="Kabul")

def validate_user(username, password):
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Users WHERE username=? AND password=?", (username, password))
    result = cursor.fetchone()
    conn.close()
    return result is not None



def fetch_all_criminals():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()

    # Fetch all records including the photo (image) data
    cursor.execute('''
        SELECT CriminalID, FullName, DateOfBirth, Age, Gender, Nationality, IdentificationNumber, LastKnownAddress, Photo
        FROM Criminals
    ''')

    data = cursor.fetchall()

    # Initialize a dictionary to store the binary image data separately
    image_data_map = {}

    # Convert any binary text fields and store binary images separately
    result = []
    for record in data:
        decoded_record = (
            record[0],  # CriminalID remains an integer
            record[1].decode('utf-8') if isinstance(record[1], bytes) else record[1],  # Convert FullName if bytes
            record[2].decode('utf-8') if isinstance(record[2], bytes) else record[2],  # Convert DateOfBirth
            record[3],  # Age remains an integer
            record[4].decode('utf-8') if isinstance(record[4], bytes) else record[4],  # Convert Gender
            record[5].decode('utf-8') if isinstance(record[5], bytes) else record[5],  # Convert Nationality
            record[6].decode('utf-8') if isinstance(record[6], bytes) else record[6],  # Convert IdentificationNumber
            record[7].decode('utf-8') if isinstance(record[7], bytes) else record[7],  # Convert LastKnownAddress
        )
        result.append(decoded_record)
        image_data_map[record[0]] = record[8]  # Store the binary photo data with the CriminalID as the key

    conn.close()

    return result, image_data_map  # Return the result (without photos) and the image_data_map

def fetch_all_guarantors():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()

    # Fetch all records including the photo (image) data
    cursor.execute('''
    SELECT GuarantorID, GuarantorFullName, RelationshipToCriminal, GuarantorContactNumber, GuarantorEmail, GuarantorAddress, IdentificationNumber, GuarantorOccupation, PaperworkDetails, CriminalID, PaperworkFiles
    FROM Guarantor 
    ''')

    data = cursor.fetchall()

    # Initialize a dictionary to store the binary image data separately
    image_data_map = {}

    # Convert any binary text fields and store binary images separately
    result = []
    for record in data:
        decoded_record = (
        record[0],  # GuarantorID
        record[1].decode('utf-8') if isinstance(record[1], bytes) else record[1],  # GuarantorFullName
        record[2].decode('utf-8') if isinstance(record[2], bytes) else record[2],  # RelationshipToCriminal
        record[3],  # GuarantorContactNumber
        record[4].decode('utf-8') if isinstance(record[4], bytes) else record[4],  # GuarantorEmail
        record[5].decode('utf-8') if isinstance(record[5], bytes) else record[5],  # GuarantorAddress
        record[6].decode('utf-8') if isinstance(record[6], bytes) else record[6],  # IdentificationNumber
        record[7].decode('utf-8') if isinstance(record[7], bytes) else record[7],  # GuarantorOccupation
        record[8].decode('utf-8') if isinstance(record[8], bytes) else record[8],  # PaperworkDetails
        record[9],  # CriminalID
    )
    result.append(decoded_record)
    image_data_map[record[0]] = record[10]  # Store the binary PaperworkFiles data with the GuarantorID as the key

    conn.close()

    return result, image_data_map  # Return the result (without PaperworkFiles) and the image_data_map

def fetch_all_criminal_record():
    conn = sqlite3.connect('criminal_system.db') 
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM CriminalRecord')
    records = cursor.fetchall()
    conn.close()
    return records

def fetch_all_case_details():
    conn = sqlite3.connect('criminal_system.db')  
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM CaseDetails')
    records = cursor.fetchall()
    conn.close()
    return records

def fetch_all_contact_information():
    conn = sqlite3.connect('criminal_system.db')  
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM ContactInformation')
    records = cursor.fetchall()
    conn.close()
    return records

def fetch_all_association_info():
    conn = sqlite3.connect('criminal_system.db')  
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM Associations')
    records = cursor.fetchall()
    conn.close()
    return records

def fetch_all_health_report():
    conn = sqlite3.connect('criminal_system.db')  
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM HealthReport')
    records = cursor.fetchall()
    conn.close()
    return records


# Database functions to retrieve data

def get_total_criminals():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM Criminals")
    total = cursor.fetchone()[0]
    conn.close()
    return total

def get_crimes_by_type():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()
    cursor.execute("SELECT CrimeType, COUNT(*) FROM CriminalRecord GROUP BY CrimeType")
    data = cursor.fetchall()
    conn.close()
    return data

def get_crime_trends():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()
    cursor.execute("""
        SELECT strftime('%Y-%m', DateOfCrime) as Month, COUNT(*) 
        FROM CriminalRecord 
        GROUP BY Month
        ORDER BY Month
    """)
    data = cursor.fetchall()
    conn.close()
    return data

def get_criminals_by_nationality():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()
    cursor.execute("SELECT Nationality, COUNT(*) FROM Criminals GROUP BY Nationality")
    data = cursor.fetchall()
    conn.close()
    return data

def get_gender_distribution():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()
    cursor.execute("SELECT Gender, COUNT(*) FROM Criminals GROUP BY Gender")
    data = cursor.fetchall()
    conn.close()
    return data

def get_criminal_ages():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()
    cursor.execute("SELECT Age FROM Criminals")
    ages = [row[0] for row in cursor.fetchall()]
    conn.close()
    return ages

def get_crimes_by_security_zone():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()
    cursor.execute("SELECT SecurityZone, COUNT(*) FROM CriminalRecord GROUP BY SecurityZone")
    data = cursor.fetchall()
    conn.close()
    return data

def get_common_crime_locations():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()
    cursor.execute("SELECT CrimeLocation, COUNT(*) FROM CriminalRecord GROUP BY CrimeLocation ORDER BY COUNT(*) DESC LIMIT 10")
    data = cursor.fetchall()
    conn.close()
    return data

def get_criminal_associations():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()
    cursor.execute("SELECT CriminalGroup, COUNT(*) FROM Associations GROUP BY CriminalGroup")
    data = cursor.fetchall()
    conn.close()
    return data

def get_guarantor_info():
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(DISTINCT CriminalID) FROM Guarantor")
    total_with_guarantors = cursor.fetchone()[0]
    conn.close()
    return total_with_guarantors


def insert_criminal(full_name, date_of_birth, age, gender, nationality, identification_number, last_known_address, image_path):
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()

    # Read image as binary
    with open(image_path, 'rb') as file:
        photo = file.read()

    cursor.execute('''
        INSERT INTO Criminals (FullName, DateOfBirth, Age, Gender, Nationality, IdentificationNumber, LastKnownAddress, Photo)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (full_name, date_of_birth, age, gender, nationality, identification_number, last_known_address, photo))

    conn.commit()
    conn.close()

def insert_criminal_record(crime_type, date_of_crime, crime_location, Security_Zone, conviction_status, sentence_duration, bail_amount, case_number, criminal_id):
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO CriminalRecord (CrimeType, DateOfCrime, CrimeLocation, SecurityZone, ConvictionStatus, SentenceDuration, BailAmount, CaseNumber, CriminalID)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (crime_type, date_of_crime, crime_location, Security_Zone, conviction_status, sentence_duration, bail_amount, case_number, criminal_id))

    conn.commit()
    conn.close()

def insert_biometric_data(facial_image_path, fingerprint_data_path, dna_data_path, face_encoding, criminal_id):
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()

    # Read facial image, fingerprint data, and DNA data as binary
    with open(facial_image_path, 'rb') as file:
        facial_image = file.read()
    with open(fingerprint_data_path, 'rb') as file:
        fingerprint_data = file.read()
    with open(dna_data_path, 'rb') as file:
        dna_data = file.read()

    cursor.execute('''
        INSERT INTO BiometricData (FacialImage, FingerprintData, DNAData, FaceEncoding, CriminalID)
        VALUES (?, ?, ?, ?, ?)
    ''', (facial_image, fingerprint_data, dna_data, face_encoding, criminal_id))

    conn.commit()
    conn.close()

def insert_contact_information(phone_number, email_address, facebook, current_address, previous_addresses, criminal_id):
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO ContactInformation (PhoneNumber, EmailAddress, FaceBook, CurrentAddress, PreviousAddresses, CriminalID)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (phone_number, email_address, facebook, current_address, previous_addresses, criminal_id))

    conn.commit()
    conn.close()

def insert_association(known_associate, criminal_group, criminal_id):
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO Associations (KnownAssociate, CriminalGroup, CriminalID)
        VALUES (?, ?, ?)
    ''', (known_associate, criminal_group, criminal_id))

    conn.commit()
    conn.close()

def insert_case_details(case_number, court_name, sentence_duration, appeal_status, criminal_id):
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO CaseDetails (CaseNumber, CourtName, SentenceDuration, AppealStatus, CriminalID)
        VALUES (?, ?, ?, ?, ?)
    ''', (case_number, court_name, sentence_duration, appeal_status, criminal_id))

    conn.commit()
    conn.close()

def insert_health_report(date_of_report, medical_conditions, mental_health_status, physical_injuries, medications, doctor_name, hospital_name, criminal_id):
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO HealthReport (DateOfReport, MedicalConditions, MentalHealthStatus, PhysicalInjuries, Medications, DoctorName, HospitalName, CriminalID)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (date_of_report, medical_conditions, mental_health_status, physical_injuries, medications, doctor_name, hospital_name, criminal_id))

    conn.commit()
    conn.close()

def insert_guarantor(guarantor_full_name, relationship_to_criminal, guarantor_contact_number, guarantor_email, guarantor_address, identification_number, guarantor_occupation, paperwork_details, criminal_id, paperwork_files_path):
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()

    # Read paperwork files as binary
    with open(paperwork_files_path, 'rb') as file:
        paperwork_files = file.read()

    cursor.execute('''
        INSERT INTO Guarantor (GuarantorFullName, RelationshipToCriminal, GuarantorContactNumber, GuarantorEmail, GuarantorAddress, IdentificationNumber, GuarantorOccupation, PaperworkDetails, CriminalID, PaperworkFiles)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (guarantor_full_name, relationship_to_criminal, guarantor_contact_number, guarantor_email, guarantor_address, identification_number, guarantor_occupation, paperwork_details, criminal_id, paperwork_files))

    conn.commit()
    conn.close()

def delete_criminal(criminal_id):
    """Function to delete a criminal record from the database by its ID"""
    conn = sqlite3.connect('criminal_system.db')
    cursor = conn.cursor()

    cursor.execute('DELETE FROM Criminals WHERE CriminalID = ?', (criminal_id,))
    # Check if the deletion was successful
    if cursor.rowcount > 0:
        messagebox.showinfo("Success", f"Criminal with ID {criminal_id} deleted successfully.")
    else:
        messagebox.showerror("Error", f"No criminal found with ID {criminal_id}.")
    
    conn.commit()
    conn.close()

# Example usage
if __name__ == "__main__":
    create_tables()
    # Insert a sample criminal record
    #insert_criminal_with_image("John Doe", "Father Doe", 38, "1985-06-15", "Male", "USA", "ID123456789", "123 Elm Street, NY", "sample_photo.jpg")
    #insert_criminal("Idrees", "12/12/24", 22, "Male", "Afghan", "123i12", "Kabul", "D:/Criminal Detection System/Images/Daniel.jpg")
    #insert_criminal_record("ljh", "12/12/25", "Mazar", "9", "Waited", 10, 10000, 21, 1)
    #insert_biometric_data("D:/Criminal Detection System/Images/Daniel.jpg", "D:/Criminal Detection System/Images/Daniel.jpg", "D:/Criminal Detection System/Images/Daniel.jpg", "D:/Criminal Detection System/Images/Daniel.jpg", 1)
    #insert_contact_information("0783847071", "idreesnajib@gmail.com", "Idrees Najib", "Kabul", "Panjsher", 1)
    #insert_association("Jamil", "Dayish", 1)
    #insert_case_details(12, "alsjdf", 15, "on", 1)
    #insert_health_report("12/12/24", "Poor", "Unstable", "yes", "Dilart H", "Shabir", "Malalai", 1)
    #insert_guarantor("Mama", "uncle", "9238424108293", "guarantor_email", "Kabul", "1218d", "Doctor", "paperwork_details", "D:/Criminal Detection System/Images/Daniel.jpg", 1)