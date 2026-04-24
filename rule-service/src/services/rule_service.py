from sqlalchemy.orm import Session
from src.models.rule import Rule
from typing import List, Optional

class RuleService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_rule(self, name: str, description: str, rule_text: str) -> Rule:
        rule = Rule(
            name=name,
            description=description,
            rule_text=rule_text
        )
        self.db.add(rule)
        self.db.commit()
        self.db.refresh(rule)
        return rule
    
    def get_rule_by_id(self, rule_id: int) -> Optional[Rule]:
        return self.db.query(Rule).filter(Rule.id == rule_id).first()
    
    def get_rule_by_name(self, name: str) -> Optional[Rule]:
        return self.db.query(Rule).filter(Rule.name == name).first()
    
    def get_all_rules(self) -> List[Rule]:
        return self.db.query(Rule).all()
    
    def update_rule(self, rule_id: int, name: str = None, description: str = None, rule_text: str = None, is_active: bool = None) -> Optional[Rule]:
        rule = self.get_rule_by_id(rule_id)
        if not rule:
            return None
        
        if name is not None:
            rule.name = name
        if description is not None:
            rule.description = description
        if rule_text is not None:
            rule.rule_text = rule_text
        if is_active is not None:
            rule.is_active = is_active
            
        rule.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(rule)
        return rule
    
    def delete_rule(self, rule_id: int) -> bool:
        rule = self.get_rule_by_id(rule_id)
        if not rule:
            return False
        
        self.db.delete(rule)
        self.db.commit()
        return True
