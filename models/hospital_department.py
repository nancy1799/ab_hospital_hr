from odoo import models, fields, api


class HospitalDepartment(models.Model):
    _name = 'hospital_department'
    _description = 'Hospital Department'

    name = fields.Char(string="Department Name", required=True, tracking=True)
    code = fields.Char(string="Code", readonly=True, copy=False, index=True, tracking=True)
    type = fields.Selection([
        ('internal', 'Internal'),
        ('external', 'External')
    ], string="Type", default='internal', tracking=True)
    active = fields.Boolean(default=True, tracking=True)

    create_date = fields.Date(string="Created On", readonly=True)

    # ✅ بعد الدمج: المانجر والدكاترة بقت من hospital_employee
    manager_id = fields.Many2one(
        'hospital_employee',
        string="Manager",
        tracking=True,
        domain="[('employee_type', '=', 'doctor'), ('department_id', '=', id)]"

    )

    doctor_ids = fields.One2many(
        'hospital_employee',
        'department_id',
        string="Doctors",
        domain=[('employee_type', '=', 'doctor')]
    )

    # تظل زي ما هي
    employee_ids = fields.One2many('hospital_employee', 'department_id', string="Employees")

    # ✅ نحسب عدد الدكاترة من جدول الموظفين اللي نوعهم doctor
    doctor_count = fields.Integer(string="Doctor Count", compute='_compute_doctor_count', store=True)

    mod_name = fields.Char(string="Modified Name", compute='_compute_mod_name', store=True)

    _sql_constraints = [
        ('unique_code', 'unique(code)', 'Department code must be unique!')
    ]

    @api.depends('doctor_ids')
    def _compute_doctor_count(self):
        for rec in self:
            rec.doctor_count = len(rec.doctor_ids.filtered(lambda d: d.employee_type == 'doctor'))

    @api.depends('name')
    def _compute_mod_name(self):
        for rec in self:
            rec.mod_name = rec.name.upper() if rec.name else ''

    def action_toggle_active(self):
        for rec in self:
            rec.active = not rec.active

    # ✅ نعدل دي كمان تفتح جدول الموظفين وتفلتر الدكاترة فقط
    def action_open_doctors(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Doctors',
            'res_model': 'hospital_employee',
            'view_mode': 'tree,form',
            'domain': [('department_id', '=', self.id), ('employee_type', '=', 'doctor')],
            'context': {'default_department_id': self.id, 'default_employee_type': 'doctor'},
            'target': 'current',
        }

    @api.model
    def _name_search(self, name='', args=None, operator='ilike', limit=100, name_get_uid=None):
        args = list(args or [])
        mod_name = name.upper()
        args += ['|', '|',
                 ('mod_name', operator, mod_name),
                 ('name', operator, name),
                 ('code', operator, name),
                 ]
        return self._search(args, limit=limit, access_rights_uid=name_get_uid)

    @api.model
    def create(self, vals):
        if not vals.get('code'):
            vals['code'] = self.env['ir.sequence'].next_by_code('hospital.department.code')
        return super(HospitalDepartment, self).create(vals)

    @api.onchange('manager_id')
    def _onchange_manager_id(self):
        return {
            'domain': {
                'manager_id': [
                    ('employee_type', '=', 'doctor'),
                    ('department_id', '=', self.id)
                ]
            }
        }