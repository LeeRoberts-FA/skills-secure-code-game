# Welcome to Secure Code Game Season-1/Level-3!

# You know how to play by now, good luck!

import os
from pathlib import Path
from flask import Flask, request

### Unrelated to the exercise -- Starts here -- Please ignore
app = Flask(__name__)
@app.route("/")
def source():
    TaxPayer('foo', 'bar').get_tax_form_attachment(request.args["input"])
    TaxPayer('foo', 'bar').get_prof_picture(request.args["input"])
### Unrelated to the exercise -- Ends here -- Please ignore

class TaxPayer:

    def __init__(self, username, password):
        self.username = username
        self.password = password
        self.prof_picture = None
        self.tax_form_attachment = None

    @staticmethod
    def _asset_path(path, suffix):
        if not path:
            return None
        root = (Path(__file__).resolve().parent / 'assets').resolve()
        candidate = (Path(__file__).resolve().parent / path).resolve()
        if not candidate.is_relative_to(root) or candidate.suffix.lower() != suffix or not candidate.is_file():
            return None
        return str(candidate)

    def get_prof_picture(self, path=None):
        return self._asset_path(path, '.png')

    def get_tax_form_attachment(self, path=None):
        if not path:
            raise ValueError('Error: Tax form is required for all users')
        return self._asset_path(path, '.pdf')
