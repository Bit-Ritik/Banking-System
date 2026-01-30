"""
Routes initialization module
"""
from . import auth_bp
from . import transactions_bp
from . import reports_bp
from . import compliance_bp
from . import analytics_bp

__all__ = ['auth_bp', 'transactions_bp', 'reports_bp', 'compliance_bp', 'analytics_bp']
