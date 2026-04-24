from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import desc, asc
import os

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'postgresql://user:password@localhost/violations_db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Violation(db.Model):
    __tablename__ = 'violations'
    id = db.Column(db.Integer, primary_key=True)
    rule_id = db.Column(db.String(50), nullable=False)
    file_name = db.Column(db.String(255), nullable=False)
    severity = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(20), nullable=False)

@app.route('/violations', methods=['GET'])
def get_violations():
    # Get query parameters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    sort_by = request.args.get('sort_by', 'created_at')
    sort_order = request.args.get('sort_order', 'desc')
    rule_id = request.args.get('rule_id')
    severity = request.args.get('severity')
    status = request.args.get('status')
    
    # Validate pagination parameters
    if per_page > 100:
        per_page = 100
    
    # Build query
    query = Violation.query
    
    # Apply filters
    if rule_id:
        query = query.filter(Violation.rule_id == rule_id)
    if severity:
        query = query.filter(Violation.severity == severity)
    if status:
        query = query.filter(Violation.status == status)
    
    # Apply sorting
    if hasattr(Violation, sort_by):
        sort_column = getattr(Violation, sort_by)
        if sort_order == 'desc':
            query = query.order_by(desc(sort_column))
        else:
            query = query.order_by(asc(sort_column))
    else:
        query = query.order_by(desc(Violation.created_at))
    
    # Execute pagination
    paginated_violations = query.paginate(page=page, per_page=per_page, error_out=False)
    
    # Format response
    violations_data = [{
        'id': v.id,
        'rule_id': v.rule_id,
        'file_name': v.file_name,
        'severity': v.severity,
        'description': v.description,
        'created_at': v.created_at.isoformat(),
        'status': v.status
    } for v in paginated_violations.items]
    
    return jsonify({
        'violations': violations_data,
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': paginated_violations.total,
            'pages': paginated_violations.pages
        }
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
