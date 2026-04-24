from typing import Dict, List, Optional, Union
from pydantic import BaseModel, Field, validator
from enum import Enum


class RuleOperator(str, Enum):
    EQUALS = "equals"
    NOT_EQUALS = "not_equals"
    CONTAINS = "contains"
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    IN_LIST = "in_list"
    NOT_IN_LIST = "not_in_list"
    REGEX_MATCH = "regex_match"


class RuleCondition(BaseModel):
    field: str = Field(..., description="Field name to evaluate")
    operator: RuleOperator = Field(..., description="Comparison operator")
    value: Union[str, int, float, List[Union[str, int, float]]] = Field(
        ..., description="Value to compare against"
    )
    
    @validator('value')
    def validate_value_for_operator(cls, v, values):
        op = values.get('operator')
        if op in [RuleOperator.IN_LIST, RuleOperator.NOT_IN_LIST]:
            if not isinstance(v, list):
                raise ValueError(f"Operator {op} requires a list value")
        elif isinstance(v, list):
            raise ValueError(f"Operator {op} does not accept list values")
        return v


class LogicalOperator(str, Enum):
    AND = "and"
    OR = "or"


class RuleGroup(BaseModel):
    operator: LogicalOperator = Field(..., description="Logical operator to apply to conditions")
    conditions: List[Union["RuleCondition", "RuleGroup"]] = Field(
        ..., description="List of conditions or nested groups"
    )

    # Enable recursive model definition
    class Config:
        arbitrary_types_allowed = True


class ActionType(str, Enum):
    FLAG = "flag"
    BLOCK = "block"
    NOTIFY = "notify"
    LOG = "log"


class ActionConfig(BaseModel):
    type: ActionType = Field(..., description="Type of action to take")
    parameters: Optional[Dict] = Field(
        default={}, description="Additional parameters for the action"
    )


class RuleDefinition(BaseModel):
    id: Optional[str] = Field(None, description="Unique identifier for the rule")
    name: str = Field(..., description="Human-readable name for the rule")
    description: Optional[str] = Field(
        None, description="Detailed description of what the rule checks"
    )
    enabled: bool = Field(True, description="Whether the rule is currently active")
    conditions: RuleGroup = Field(..., description="Root condition group for the rule")
    actions: List[ActionConfig] = Field(
        ..., description="Actions to take when rule is violated"
    )
    severity: int = Field(
        ..., ge=1, le=5, description="Severity level from 1 (low) to 5 (critical)"
    )
    tags: List[str] = Field(
        default=[], description="Tags for categorizing and filtering rules"
    )

    @validator('actions')
    def validate_actions(cls, v):
        if len(v) == 0:
            raise ValueError("At least one action must be defined")
        return v

# Update forward references
RuleGroup.update_forward_refs()
