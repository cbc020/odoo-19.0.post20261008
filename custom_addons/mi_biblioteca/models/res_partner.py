from odoo import api, fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    es_socio = fields.Boolean(string='Es socio de la biblioteca')
    prestamo_ids = fields.One2many('biblioteca.prestamo', 'socio_id',
                                   string='Préstamos')
    num_prestamos = fields.Integer(string='Nº de préstamos',
                                   compute='_compute_num_prestamos')

    @api.depends('prestamo_ids')
    def _compute_num_prestamos(self):
        for partner in self:
            partner.num_prestamos = len(partner.prestamo_ids)