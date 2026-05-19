from flask import Flask, render_template, request, jsonify, redirect
import mysql.connector

app = Flask(__name__)

# =========================================
# DATABASE CONNECTION
# =========================================

db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="chatbot_db"
)

cursor = db.cursor(dictionary=True)

# =========================================
# HOME PAGE
# =========================================

@app.route("/")
def home():

    return render_template("index.html")

# =========================================
# ADMIN PAGE
# =========================================

@app.route("/admin")
def admin():

    cursor.execute("SELECT * FROM hospital_data")

    data = cursor.fetchall()

    return render_template("admin.html", data=data)

# =========================================
# INTELLIGENT CHATBOT
# =========================================

@app.route("/get", methods=["POST"])
def chatbot():

    user_message = request.form["message"].lower()

    # =========================================
    # STOP WORDS
    # =========================================

    stop_words = [

        "what",
        "who",
        "is",
        "the",
        "a",
        "an",
        "about",
        "show",
        "give",
        "tell",
        "me",
        "which",
        "patient",
        "patients",
        "doctor",
        "doctors",
        "department",
        "details",
        "detail",
        "record",
        "records",
        "has",
        "have",
        "with",
        "for",
        "find",
        "search",
        "get",
        "please",
        "of",
        "name",
        "info",
        "information",
        "data"

    ]

    # =========================================
    # CLEAN INPUT
    # =========================================

    words = user_message.split()

    keywords = []

    for word in words:

        clean_word = word.replace("?", "") \
                         .replace(".", "") \
                         .replace(",", "") \
                         .replace("!", "")

        if clean_word not in stop_words:

            keywords.append(clean_word)

    # =========================================
    # NO VALID INPUT
    # =========================================

    if len(keywords) == 0:

        return jsonify({
            "reply": "Please enter a meaningful hospital query."
        })

    # =========================================
    # DYNAMIC SQL SEARCH
    # =========================================

    sql = "SELECT * FROM hospital_data WHERE "

    conditions = []

    values = []

    for keyword in keywords:

        condition = """

        (
            patient_name LIKE %s
            OR diagnosis LIKE %s
            OR consulted_doctor LIKE %s
            OR department LIKE %s
            OR medical_history LIKE %s
            OR medication LIKE %s
        )

        """

        conditions.append(condition)

        keyword_value = "%" + keyword + "%"

        values.extend([

            keyword_value,
            keyword_value,
            keyword_value,
            keyword_value,
            keyword_value,
            keyword_value

        ])

    # IMPORTANT FIX → OR INSTEAD OF AND
    sql += " OR ".join(conditions)

    # =========================================
    # EXECUTE QUERY
    # =========================================

    cursor.execute(sql, values)

    results = cursor.fetchall()

    # =========================================
    # RESULTS FOUND
    # =========================================

    if results:

        replies = []

        for row in results:

            reply = f"""

<b>Patient Name:</b> {row['patient_name']}<br><br>

<b>Diagnosis:</b> {row['diagnosis']}<br><br>

<b>Consulted Doctor:</b> {row['consulted_doctor']}<br><br>

<b>Department:</b> {row['department']}<br><br>

<b>Medical History:</b> {row['medical_history']}<br><br>

<b>Medication:</b> {row['medication']}<br><br>

"""

            replies.append(reply)

        final_reply = "<hr>".join(replies)

        return jsonify({
            "reply": final_reply
        })

    # =========================================
    # NO RESULTS
    # =========================================

    else:

        return jsonify({
            "reply": "No matching hospital records found."
        })

# =========================================
# ADD PATIENT
# =========================================

@app.route("/add", methods=["POST"])
def add_patient():

    patient_name = request.form["patient_name"]

    diagnosis = request.form["diagnosis"]

    consulted_doctor = request.form["consulted_doctor"]

    department = request.form["department"]

    medical_history = request.form["medical_history"]

    medication = request.form["medication"]

    sql = """

    INSERT INTO hospital_data

    (
        patient_name,
        diagnosis,
        consulted_doctor,
        department,
        medical_history,
        medication
    )

    VALUES (%s, %s, %s, %s, %s, %s)

    """

    values = (

        patient_name,
        diagnosis,
        consulted_doctor,
        department,
        medical_history,
        medication

    )

    cursor.execute(sql, values)

    db.commit()

    return redirect("/admin")

# =========================================
# UPDATE PATIENT
# =========================================

@app.route("/edit/<int:id>", methods=["POST"])
def edit_patient(id):

    patient_name = request.form["patient_name"]

    diagnosis = request.form["diagnosis"]

    consulted_doctor = request.form["consulted_doctor"]

    department = request.form["department"]

    medical_history = request.form["medical_history"]

    medication = request.form["medication"]

    sql = """

    UPDATE hospital_data

    SET

    patient_name=%s,
    diagnosis=%s,
    consulted_doctor=%s,
    department=%s,
    medical_history=%s,
    medication=%s

    WHERE id=%s

    """

    values = (

        patient_name,
        diagnosis,
        consulted_doctor,
        department,
        medical_history,
        medication,
        id

    )

    cursor.execute(sql, values)

    db.commit()

    return redirect("/admin")

# =========================================
# DELETE PATIENT
# =========================================

@app.route("/delete/<int:id>")
def delete_patient(id):

    sql = "DELETE FROM hospital_data WHERE id=%s"

    cursor.execute(sql, (id,))

    db.commit()

    return redirect("/admin")

# =========================================
# RUN APP
# =========================================

if __name__ == "__main__":

    app.run(debug=True)