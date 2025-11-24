from odoo import models, fields, api
from datetime import date

class HospitalEmployee(models.Model):
    _name = "hospital_employee"
    _description = "Hospital Employee"

    name = fields.Char(string="Employee Name", required=True, tracking=True)
    employee_code = fields.Char(string="Employee Code", readonly=True, copy=False, index=True, tracking=True)
    job_title = fields.Char(string="Job Title", tracking=True)

    # نوع الموظف (دكتور / ممرض / إداري...)
    employee_type = fields.Selection([
        ('doctor', 'Doctor'),
        ('nurse', 'Nurse'),
        ('admin', 'Administration'),
        ('other', 'Other')
    ], string="Employee Type", default='other', tracking=True)

    state = fields.Selection([
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    ], string="Status", default='active', tracking=True)

    # القسم
    department_id = fields.Many2one("hospital_department", string="Department")

    # بيانات خاصة بالدكاترة
    specialization = fields.Char(string="Specialization", tracking=True)
    email = fields.Char(string="Email")
    phone = fields.Char(string="Phone")
    join_date = fields.Date(string="Join Date", tracking=True)
    years_of_experience = fields.Integer(string="Years of Experience", compute="_compute_years_experience", store=True)




    # بيانات أساسية للـ HR
    hire_date = fields.Date(string="Hire Date")
    salary = fields.Float(string="Basic Salary")
    active = fields.Boolean(string="Active", default=True)

# حساب عدد سنوات الخبرة
    @api.depends('join_date')
    def _compute_years_experience(self):
        for rec in self:
            if rec.join_date:
                rec.years_of_experience = date.today().year - rec.join_date.year
            else:
                rec.years_of_experience = 0



    @api.model
    def create(self, vals):
        if not vals.get('employee_code'):
            vals['employee_code'] = self.env['ir.sequence'].next_by_code('hospital.employee.code')
        return super(HospitalEmployee, self).create(vals)







