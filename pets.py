
import pymysql
from flask import Blueprint, render_template, request, redirect, session, flash
from db import get_db

pets_bp = Blueprint("pets", __name__)


# LIST CUSTOMER'S PETS
@pets_bp.route("/my_pets")
def my_pets():
    if session.get("account_type") != "Customer":
        return redirect("/login")

    customer_id = session.get("account_id")

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT Pet_Name, Pet_Age, Pet_Breed, Pet_Notes "
                "FROM Pet WHERE Customer_ID = %s",
                (customer_id,)
            )
            pets = cur.fetchall()
    finally:
        conn.close()

    return render_template("my_pets.html", pets=pets)


# ADD A PET
@pets_bp.route("/add_pet", methods=["GET", "POST"])
def add_pet():
    if session.get("account_type") != "Customer":
        return redirect("/login")

    if request.method == "GET":
        return render_template("add_pet.html")

    customer_id = session.get("account_id")

    pet_name = request.form.get("Pet_Name", "").strip()
    pet_age = request.form.get("Pet_Age", "").strip()
    pet_breed = request.form.get("Pet_Breed", "").strip()
    pet_notes = request.form.get("Pet_Notes", "").strip()

    # Validate required fields
    if not pet_name or not pet_age or not pet_breed:
        flash("Please fill in the pet's name, age, and breed.")
        return redirect("/add_pet")

    # Validate age
    try:
        pet_age = int(pet_age)
        if pet_age < 0:
            flash("Pet age cannot be negative.")
            return redirect("/add_pet")
    except ValueError:
        flash("Please enter a valid age.")
        return redirect("/add_pet")

    # Validate field lengths
    if len(pet_name) > 50 or len(pet_breed) > 75 or len(pet_notes) > 500:
        flash("One or more fields are too long.")
        return redirect("/add_pet")

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO Pet "
                "(Customer_ID, Pet_Name, Pet_Age, Pet_Breed, Pet_Notes) "
                "VALUES (session.get("account_id"), request.form.get("Pet_Name", "").strip(), request.form.get("Pet_Age", "").strip(), request.form.get("Pet_Breed", "").strip(), request.form.get("Pet_Notes", "").strip())",
                (customer_id, pet_name, pet_age, pet_breed, pet_notes or None)
            )

        flash("Pet added successfully.")
        return redirect("/my_pets")

    except pymysql.err.IntegrityError:
        flash("A pet with that name already exists.")
        return redirect("/add_pet")

    finally:
        conn.close()


# EDIT A PET
@pets_bp.route("/edit_pet", methods=["GET", "POST"])
def edit_pet():
    if session.get("account_type") != "Customer":
        return redirect("/login")

    customer_id = session.get("account_id")

    if request.method == "GET":
        pet_name = request.args.get("pet_name", "").strip()

        conn = get_db()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    "SELECT Pet_Name, Pet_Age, Pet_Breed, Pet_Notes "
                    "FROM Pet WHERE Customer_ID = %s AND Pet_Name = %s",
                    (customer_id, pet_name)
                )
                pet = cur.fetchone()
        finally:
            conn.close()

        if pet is None:
            flash("Pet not found.")
            return redirect("/my_pets")

        return render_template("edit_pet.html", pet=pet)

    # POST: save changes
    pet_name = request.form.get("Pet_Name", "").strip()
    pet_age = request.form.get("Pet_Age", "").strip()
    pet_breed = request.form.get("Pet_Breed", "").strip()
    pet_notes = request.form.get("Pet_Notes", "").strip()

    if not pet_name or not pet_age or not pet_breed:
        flash("Please fill in the pet's age and breed.")
        return redirect("/my_pets")

    try:
        pet_age = int(pet_age)
        if pet_age < 0:
            flash("Pet age cannot be negative.")
            return redirect("/my_pets")
    except ValueError:
        flash("Please enter a valid age.")
        return redirect("/my_pets")

    if len(pet_breed) > 75 or len(pet_notes) > 500:
        flash("One or more fields are too long.")
        return redirect("/my_pets")

    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE Pet SET Pet_Age = %s, Pet_Breed = %s, Pet_Notes = %s "
                "WHERE Customer_ID = %s AND Pet_Name = %s",
                (pet_age, pet_breed, pet_notes or None, customer_id, pet_name)
            )

        flash("Pet updated successfully.")
        return redirect("/my_pets")

    finally:
        conn.close()


# DELETE A PET
@pets_bp.route("/delete_pet", methods=["POST"])
def delete_pet():
    if session.get("account_type") != "Customer":
        return redirect("/login")

    customer_id = session.get("account_id")
    pet_name = request.form.get("Pet_Name", "").strip()

    conn = get_db()
    try:
        with conn.cursor() as cur:

            # Check whether the pet is in an active request
            cur.execute(
                "SELECT CR.Request_ID "
                "FROM Request_Pet RP "
                "JOIN Customer_Requests CR ON RP.Request_ID = CR.Request_ID "
                "WHERE RP.Customer_ID = %s "
                "AND RP.Pet_Name = %s "
                "AND CR.Status IN ('Pending', 'Accepted')",
                (customer_id, pet_name)
            )

            if cur.fetchone():
                flash("You cannot delete a pet that is part of an active request.")
                return redirect("/my_pets")

            # Attempt to delete the pet
            cur.execute(
                "DELETE FROM Pet "
                "WHERE Customer_ID = %s AND Pet_Name = %s",
                (customer_id, pet_name)
            )

            if cur.rowcount == 0:
                flash("Pet not found.")
            else:
                flash("Pet deleted successfully.")

        return redirect("/my_pets")

    except pymysql.err.IntegrityError:
        flash("This pet is associated with an existing request and cannot be deleted.")

        return redirect("/my_pets")

    finally:
        conn.close()
