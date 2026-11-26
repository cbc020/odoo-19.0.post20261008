from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError
from datetime import timedelta


class BibliotecaPrestamo(models.Model):
    _name = 'biblioteca.prestamo'
    _description = 'Préstamo de Libro'

    name = fields.Char(string='Referencia', required=True, copy=False, readonly=True, default='Nuevo')
    libro_id = fields.Many2one('biblioteca.libro', string='Libro', required=True)
    socio_id = fields.Many2one('res.partner', string='Socio', required=True)
    fecha_prestamo = fields.Date(string='Fecha de préstamo', default=fields.Date.today, required=True)
    dias = fields.Integer(string='Días de préstamo', default=15, required=True)
    fecha_prevista = fields.Date(string='Devolución prevista', compute='_compute_fecha_prevista', store=True)
    fecha_devolucion = fields.Date(string='Fecha de devolución')
    estado = fields.Selection([
        ('borrador', 'Borrador'),
        ('prestado', 'Prestado'),
        ('devuelto', 'Devuelto'),
    ], string='Estado', default='borrador', required=True)
    retrasado = fields.Boolean(string='Retrasado', compute='_compute_retrasado')

    # ---------- Campos calculados ----------
    @api.depends('fecha_prestamo', 'dias')
    def _compute_fecha_prevista(self):
        for record in self:
            if record.fecha_prestamo and record.dias:
                record.fecha_prevista = record.fecha_prestamo + timedelta(days=record.dias)
            else:
                record.fecha_prevista = False

    @api.depends('fecha_prevista', 'estado')
    def _compute_retrasado(self):
        hoy = fields.Date.today()
        for record in self:
            record.retrasado = bool(
                record.estado == 'prestado'
                and record.fecha_prevista
                and record.fecha_prevista < hoy
            )

    # ---------- Restricción ----------
    @api.constrains('dias')
    def _check_dias(self):
        for record in self:
            if record.dias < 1 or record.dias > 60:   # ajusta el máximo al de tu PDF
                raise ValidationError("Los días de préstamo deben estar entre 1 y 60.")

    # ---------- Secuencia ----------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'Nuevo') == 'Nuevo':
                vals['name'] = self.env['ir.sequence'].next_by_code('biblioteca.prestamo') or 'Nuevo'
        return super().create(vals_list)

    # ---------- Botones del flujo ----------
    def action_prestar(self):
        for record in self:
            if not record.libro_id.disponible:
                raise UserError("El libro «%s» no está disponible." % record.libro_id.name)
            record.libro_id.disponible = False
            record.estado = 'prestado'

    def action_devolver(self):
        for record in self:
            record.fecha_devolucion = fields.Date.today()
            record.libro_id.disponible = True
            record.estado = 'devuelto'