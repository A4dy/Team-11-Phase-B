from flask import Blueprint, render_template, request, redirect, session, flash
from db import get_db

sitters_bp = Blueprint("sitters", __name__)

# ROUTES TO BUILD (customers only):
#   /search_sitters            Read: the search page with filters
#   /sitter/<int:sitter_id>    Read: one sitter's profile and windows
#search form should not change data it should only look things up
#you should use search_sitters.html and view_sitter.html (someone needs to make that last one)


@sitters_bp.route("/search_sitters")
def search_sitters():
    if session.get("account_type") != "Customer":
        return redirect("/login")
    return "search_sitters works"
