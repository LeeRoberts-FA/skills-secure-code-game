'''
Welcome to Secure Code Game Season-1/Level-1!

Follow the instructions below to get started:

1. tests.py is passing but code.py is vulnerable
2. Review the code. Can you spot the bug?
3. Fix the code but ensure that tests.py passes
4. Run hack.py and if passing then CONGRATS!
5. If stuck then read the hint
6. Compare your solution with solution.py
'''

from collections import namedtuple
from decimal import Decimal, InvalidOperation, localcontext

Order = namedtuple('Order', 'id, items')
Item = namedtuple('Item', 'type, description, amount, quantity')

def validorder(order: Order):
    with localcontext() as context:
        context.prec = 100
        net = Decimal(0)
        payable = Decimal(0)
        try:
            for item in order.items:
                if item.type not in ('payment', 'product'):
                    return 'Invalid item type: %s' % item.type
                amount = Decimal(str(item.amount))
                if not amount.is_finite() or abs(amount) > Decimal('1e30'):
                    return 'Invalid amount'
                if item.type == 'payment':
                    net += amount
                else:
                    quantity = Decimal(str(item.quantity))
                    if not quantity.is_finite() or quantity <= 0 or quantity != quantity.to_integral_value():
                        return 'Invalid quantity'
                    if amount < 0 or quantity > Decimal('1e30'):
                        return 'Invalid product amount or quantity'
                    cost = amount * quantity
                    payable += cost
                    net -= cost
            if payable > Decimal('1000000'):
                return 'Total amount payable for an order exceeded'
            if net != 0:
                return f'Order ID: {order.id} - Payment imbalance: ${net:.2f}'
            return f'Order ID: {order.id} - Full payment received!'
        except (InvalidOperation, ValueError, TypeError):
            return 'Invalid order amount or quantity'
