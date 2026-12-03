import logging
from functools import partial

from odoo import fields, models

_logger = logging.getLogger(__name__)

_FIELD_NAME = "l10n_pt_attachment_count"
_COMPUTE_NAME = "_compute_l10n_pt_attachment_count"


class HrPayslip(models.Model):
    _inherit = "hr.payslip"

    # The ptplus_payroll compute does not assign a value for payslips that
    # have no attachments, so reading the field crashes with "Compute method
    # failed to assign". Redirect the compute to the wrapper below.
    l10n_pt_attachment_count = fields.Integer(compute=_COMPUTE_NAME)

    def _compute_l10n_pt_attachment_count(self):
        original = getattr(super(), _COMPUTE_NAME, None) or self._original_compute(
            _FIELD_NAME
        )
        if original is not None:
            original()
        else:
            _logger.warning(
                "Original compute for %s not found; defaulting to 0", _FIELD_NAME
            )
        field = self._fields[_FIELD_NAME]
        for slip in self:
            if not self.env.cache.contains(slip, field):
                slip.l10n_pt_attachment_count = 0

    def _original_compute(self, field_name):
        """Return the compute this module replaced on ``field_name``."""
        for klass in type(self).__mro__:
            field = klass.__dict__.get(field_name)
            if field is None or field.compute == _COMPUTE_NAME:
                continue
            compute = field.compute
            if compute is None:
                continue
            if isinstance(compute, str):
                return getattr(self, compute)
            try:
                return compute.__get__(self)
            except AttributeError:
                return partial(compute, self)
        return None
