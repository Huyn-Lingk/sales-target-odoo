# -*- coding: utf-8 -*-

from odoo import api, SUPERUSER_ID


def post_init_hook(cr, registry):
    """Post-installation hook to setup auto-tracking"""
    env = api.Environment(cr, SUPERUSER_ID, {})
    
    # Override sale.order write method to track target updates
    def _sale_order_write(self, vals):
        result = super(type(self), self).write(vals)
        
        # If state changed to 'sale' (confirmed), update targets
        if 'state' in vals and vals['state'] == 'sale':
            sales_target = env['sales.target']
            sales_target._update_target_from_sale_order(self)
        
        return result
    
    # Override account.move write method to track invoice updates
    def _account_move_write(self, vals):
        result = super(type(self), self).write(vals)
        
        # If state changed to 'posted' (validated), update targets
        if 'state' in vals and vals['state'] == 'posted':
            sales_target = env['sales.target']
            sales_target._update_target_from_invoice(self)
        
        # If payment_state changed to 'paid', update targets
        if 'payment_state' in vals and vals['payment_state'] == 'paid':
            sales_target = env['sales.target']
            sales_target._update_target_from_invoice(self)
        
        return result
    
    # Apply the overrides
    from odoo.addons.sale.models.sale_order import SaleOrder
    from odoo.addons.account.models.account_move import AccountMove
    
    SaleOrder.write = _sale_order_write
    AccountMove.write = _account_move_write

