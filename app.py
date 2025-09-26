import streamlit as st
import hashlib
import datetime
import os
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch

# ---------------- Blockchain -----------------
class Block:
    def __init__(self, index, timestamp, data, previous_hash):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.hash = self.calculate_hash()

    def calculate_hash(self):
        block_string = f"{self.index}{self.timestamp}{self.data}{self.previous_hash}"
        return hashlib.sha256(block_string.encode()).hexdigest()


class Blockchain:
    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        return Block(0, str(datetime.datetime.now()), "Genesis Block", "0")

    def get_latest_block(self):
        return self.chain[-1]

    def add_block(self, data):
        latest_block = self.get_latest_block()
        new_block = Block(len(self.chain), str(datetime.datetime.now()), data, latest_block.hash)
        self.chain.append(new_block)

    def verify_certificate(self, name, uid):
        for block in self.chain:
            if isinstance(block.data, dict) and block.data.get("name") == name and block.data.get("uid") == uid:
                return True, block.data
        return False, None


# ---------------- Certificate Generator -----------------
def generate_certificate(name, uid, course, filename="certificate.pdf"):
    c = canvas.Canvas(filename, pagesize=landscape(A4))
    width, height = landscape(A4)

    # Border
    c.setLineWidth(4)
    c.rect(30, 30, width - 60, height - 60)

    # Logo inside border
    logo_path = "Screenshot 2025-06-30 132830.png"  # keep CU logo in same folder
    if os.path.exists(logo_path):
        c.drawImage(logo_path, 50, height - 150, width=120, height=100, preserveAspectRatio=True, mask="auto")

    # Title
    c.setFont("Helvetica-Bold", 28)
    c.drawCentredString(width / 2, height - 100, "Certificate of Participation")

    # Body text
    c.setFont("Helvetica", 14)
    text = f"""This is to proudly certify that
{name}
has been awarded this certificate in recognition of his/her valuable presence 
and wholehearted participation in {course}, organized by Chandigarh University.

During the course of this program, he/she has exhibited remarkable enthusiasm, sincerity, and dedication. 
His/Her willingness to learn, active involvement, and positive attitude have contributed significantly 
to the success of the event.

This certificate is a testimony of his/her genuine efforts and constructive engagement, 
which have left a lasting impression. We truly appreciate the commitment, discipline, and energy 
demonstrated throughout the activity.

We extend our warmest congratulations and best wishes for his/her continued personal, academic, 
and professional growth, and hope that this achievement will inspire further accomplishments in the future.
"""
    text_obj = c.beginText(100, height - 220)
    text_obj.setFont("Helvetica", 14)
    for line in text.split("\n"):
        text_obj.textLine(line)
    c.drawText(text_obj)

    # HOD and Deputy HOD names
    c.setFont("Helvetica-Bold", 14)
    c.drawString(100, 100, "HOD: Dr. Vipin Sharma")
    c.drawString(width - 300, 100, "Deputy HOD: Dr. Divya Dang")

    # Date (Dynamic)
    today_date = datetime.date.today().strftime("%d-%m-%Y")
    c.setFont("Helvetica", 12)
    c.drawRightString(width - 50, 50, f"Date: {today_date}")

    c.save()


# ---------------- Streamlit UI -----------------
st.set_page_config(page_title="Blockchain Certificate Verification", layout="wide")
st.title("🎓 Blockchain-based Student Certificate Verification")

blockchain = Blockchain()

menu = st.sidebar.radio("Menu", ["Add Certificate", "View Blockchain", "Verify Certificate"])

if menu == "Add Certificate":
    st.subheader("Add Student Certificate")
    name = st.text_input("Student Name")
    uid = st.text_input("Student UID (Mandatory)")
    course = st.text_input("Event/Course Name")

    if st.button("Generate & Add to Blockchain"):
        if not uid.strip():
            st.error("UID is mandatory! Certificate will not be issued.")
        else:
            data = {"name": name, "uid": uid, "course": course}
            blockchain.add_block(data)

            generate_certificate(name, uid, course, "certificate.pdf")
            with open("certificate.pdf", "rb") as pdf_file:
                st.download_button("📥 Download Certificate", pdf_file, file_name="certificate.pdf")

            st.success("✅ Certificate added to blockchain and generated successfully!")

elif menu == "View Blockchain":
    st.subheader("Blockchain Data")
    for block in blockchain.chain:
        st.json({
            "Index": block.index,
            "Timestamp": block.timestamp,
            "Data": block.data,
            "Hash": block.hash,
            "Previous Hash": block.previous_hash
        })

elif menu == "Verify Certificate":
    st.subheader("Verify Certificate")
    name = st.text_input("Enter Student Name")
    uid = st.text_input("Enter Student UID")

    if st.button("Verify"):
        found, data = blockchain.verify_certificate(name, uid)
        if found:
            st.success(f"✅ Certificate verified for {data['name']} (UID: {data['uid']})")
        else:
            st.error("❌ Certificate not found in blockchain!")