from flask import Blueprint, render_template, request, redirect, session, flash
from db import get_db

pets_bp = Blueprint("pets", __name__)

# ROUTES TO BUILD (customers only):
#   /my_pets        Read: list this customer's pets
#   /add_pet        Create: Show the form then when its submitted save the pet
#   /edit_pet       Update: change age, breed, notes (not the name)
#   /delete_pet     Delete: delete the pet
#remember to validate pets, like they can have a negative age and so on
#also make sure you deal with customers trying to delete a pet in an active request
#you should use add_pet.html my_pets.html and edit_pet.html (you'll need to make those last two unless someone else does)

#testing I created it right
@pets_bp.route("/my_pets")
def my_pets():
    if session.get("account_type") != "Customer":
        return redirect("/login")
    return "my_pets works"
