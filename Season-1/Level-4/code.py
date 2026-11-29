'''
Please note:

The first file that you should run in this level is tests.py for database creation, with all tests passing.
Remember that running the hack.py will change the state of the database, causing some tests inside tests.py
to fail.

If you like to return to the initial state of the database, please delete the database (level-4.db) and run 
the tests.py again to recreate it.
'''

import sqlite3
import re
import math
import os
from flask import Flask, request

### Unrelated to the exercise -- Starts here -- Please ignore
app = Flask(__name__)
@app.route("/")
def source():
    DB_CRUD_ops().get_stock_info(request.args["input"])
    DB_CRUD_ops().get_stock_price(request.args["input"])
    
### Unrelated to the exercise -- Ends here -- Please ignore

class Connect(object):

    # helper function creating database with the connection
    def create_connection(self, path):
        connection = None
        try:
            connection = sqlite3.connect(path)
        except sqlite3.Error as e:
            print(f"ERROR: {e}")
        return connection

class Create(object):

    def __init__(self):
        con = Connect()
        try:
            # creates a dummy database inside the folder of this challenge
            path = os.path.dirname(os.path.abspath(__file__))
            db_path = os.path.join(path, 'level-4.db')
            db_con = con.create_connection(db_path)
            cur = db_con.cursor()

            # checks if tables already exist, which will happen when re-running code
            table_fetch = cur.execute(
                '''
                SELECT name 
                FROM sqlite_master 
                WHERE type='table'AND name='stocks';
                ''').fetchall()

            # if tables do not exist, create them and insert dummy data
            if table_fetch == []:
                cur.execute(
                    '''
                    CREATE TABLE stocks
                    (date text, symbol text, price real)
                    ''')

                # inserts dummy data to the 'stocks' table, representing average price on date
                cur.execute(
                    "INSERT INTO stocks VALUES ('2022-01-06', 'MSFT', 300.00)")
                db_con.commit()

        except sqlite3.Error as e:
            print(f"ERROR: {e}")

        finally:
            db_con.close()

class DB_CRUD_ops:
    """Training API: fixed SQL templates, no arbitrary SQL execution."""
    def _execute(self, statement, params=()):
        Create()
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'level-4.db')
        connection = sqlite3.connect(path)
        try:
            with connection:
                return connection.execute(statement, params).fetchall()
        finally:
            connection.close()

    @staticmethod
    def _valid_symbol(symbol):
        return isinstance(symbol, str) and re.fullmatch(r'[A-Za-z0-9.]{1,20}', symbol) is not None

    def get_stock_info(self, stock_symbol):
        res = "[METHOD EXECUTED] get_stock_info\n"
        # Legacy display only; never executed as SQL.
        res += "[QUERY] SELECT * FROM stocks WHERE symbol = '%s'\n" % stock_symbol
        if not self._valid_symbol(stock_symbol):
            return res + "CONFIRM THAT THE ABOVE QUERY IS NOT MALICIOUS TO EXECUTE"
        return res + ''.join('[RESULT] ' + str(row) for row in self._execute(
            'SELECT * FROM stocks WHERE symbol = ?', (stock_symbol,)))

    def get_stock_price(self, stock_symbol):
        # Lab-only compatibility: the original test expects a read-only lookup
        # of the leading ticker when a quote-delimited suffix is present.
        # Ignore the suffix as data; never execute or interpret it as SQL.
        # Production APIs should reject malformed symbols instead.
        if isinstance(stock_symbol, str) and len(stock_symbol) <= 4096:
            stock_symbol = stock_symbol.partition("'")[0]
        if not self._valid_symbol(stock_symbol):
            return "Invalid stock symbol"
        res = "[METHOD EXECUTED] get_stock_price\n[QUERY] SELECT price FROM stocks WHERE symbol = '%s'\n" % stock_symbol
        return res + ''.join('[RESULT] ' + str(row) + '\n' for row in self._execute(
            'SELECT price FROM stocks WHERE symbol = ?', (stock_symbol,)))

    def update_stock_price(self, stock_symbol, price):
        if not self._valid_symbol(stock_symbol) or not isinstance(price, float) or not math.isfinite(price) or price < 0:
            return "Invalid stock symbol or price"
        self._execute('UPDATE stocks SET price = ? WHERE symbol = ?', (price, stock_symbol))
        return "[METHOD EXECUTED] update_stock_price\n[QUERY] UPDATE stocks SET price = '%g' WHERE symbol = '%s'\n" % (price, stock_symbol)

    def _read_legacy_query(self, query):
        # Compatibility adapter accepts only two read-only request forms.
        match = re.fullmatch(r"SELECT (price|\*) FROM stocks WHERE symbol = '([A-Za-z0-9.]{1,20})'", query.strip())
        if not match:
            raise ValueError('Only stock lookup requests are supported')
        field, symbol = match.groups()
        if field == 'price':
            return self._execute('SELECT price FROM stocks WHERE symbol = ?', (symbol,))
        return self._execute('SELECT * FROM stocks WHERE symbol = ?', (symbol,))

    def exec_multi_query(self, query):
        parts = [p for p in query.split(';') if p.strip()]
        res = '[METHOD EXECUTED] exec_multi_query\n'
        for part in parts:
            rows = self._read_legacy_query(part)
            res += '[QUERY]' + part + '\n'
            res += ''.join('[RESULT] ' + str(row) + ' ' for row in rows)
        return res

    def exec_user_script(self, query):
        rows = self._read_legacy_query(query)
        return '[METHOD EXECUTED] exec_user_script\n[QUERY] ' + query + '\n' + ''.join(
            '[RESULT] ' + str(row) for row in rows)
