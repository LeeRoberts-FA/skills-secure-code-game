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
        # This lab ships exactly two approved assets. Treat external paths as
        # identifiers, not filesystem paths, and never join untrusted input.
        root = Path(__file__).resolve().parent
        assets = root / 'assets'
        allowed = {'.png': assets / 'prof_picture.png',
                   '.pdf': assets / 'tax_form.pdf'}
        candidate = allowed.get(suffix)
        if not isinstance(path, str) or candidate is None:
            return None
        if path not in (str(candidate.relative_to(root)), str(candidate)):
            return None
        # The trusted fixture must not point outside its directory via symlink.
        if candidate.is_symlink() or candidate.resolve().parent != assets.resolve() or not candidate.is_file():
            return None
        return str(candidate)

    def get_prof_picture(self, path=None):
        return self._asset_path(path, '.png')

    def get_tax_form_attachment(self, path=None):
        if not path:
            raise ValueError('Error: Tax form is required for all users')
        return self._asset_path(path, '.pdf')
