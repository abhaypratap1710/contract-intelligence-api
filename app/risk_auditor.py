import re
from typing import List, Dict
import logging

from app.models import RiskFinding, RiskSeverity

logger = logging.getLogger(__name__)


class RiskAuditor:
    """Audit contracts for risky clauses."""
    
    # Risk patterns with severity and descriptions
    RISK_PATTERNS = [
        {
            'type': 'auto_renewal',
            'patterns': [
                r'automatic(?:ally)?\s+renew(?:al|s)?',
                r'auto-renew',
                r'shall.*?renew.*?automatic',
            ],
            'check_notice_period': True,
            'severity': RiskSeverity.HIGH,
            'description': 'Automatic renewal clause detected',
            'recommendation': 'Review notice period requirements and ensure adequate time to cancel'
        },
        {
            'type': 'unlimited_liability',
            'patterns': [
                r'unlimited\s+liability',
                r'liability.*?(?:not|no).*?limit',
                r'without.*?limit.*?liability',
            ],
            'severity': RiskSeverity.CRITICAL,
            'description': 'Unlimited liability exposure',
            'recommendation': 'Negotiate a reasonable liability cap to limit financial exposure'
        },
        {
            'type': 'broad_indemnity',
            'patterns': [
                r'indemnify.*?(?:from|against).*?(?:any|all).*?claims',
                r'hold\s+harmless.*?(?:any|all).*?claims',
                r'defend,\s*indemnify,\s*and\s*hold\s*harmless',
            ],
            'severity': RiskSeverity.HIGH,
            'description': 'Broad indemnification clause',
            'recommendation': 'Consider limiting indemnity to claims arising from specific acts or omissions'
        },
        {
            'type': 'unilateral_termination',
            'patterns': [
                r'(?:may|can)\s+terminate.*?(?:at\s+any\s+time|without\s+cause)',
                r'terminate.*?(?:sole\s+discretion|without\s+(?:cause|reason))',
            ],
            'severity': RiskSeverity.MEDIUM,
            'description': 'Unilateral termination rights',
            'recommendation': 'Request mutual termination rights or require cause for termination'
        },
        {
            'type': 'perpetual_confidentiality',
            'patterns': [
                r'confidential.*?perpetual',
                r'confidentiality.*?(?:indefinite|without\s+time\s+limit)',
                r'confidential.*?(?:forever|permanent)',
            ],
            'severity': RiskSeverity.MEDIUM,
            'description': 'Perpetual confidentiality obligation',
            'recommendation': 'Consider a reasonable time limit (e.g., 5-7 years) for confidentiality'
        },
        {
            'type': 'ip_assignment',
            'patterns': [
                r'assign(?:s|ment).*?all.*?intellectual\s+property',
                r'(?:transfer|convey).*?all.*?(?:ip|intellectual\s+property)',
                r'work(?:s)?\s+for\s+hire',
            ],
            'severity': RiskSeverity.HIGH,
            'description': 'Broad intellectual property assignment',
            'recommendation': 'Clarify scope of IP assignment and retain background IP rights'
        },
        {
            'type': 'no_warranty',
            'patterns': [
                r'(?:as\s+is|as-is).*?without.*?warrant(?:y|ies)',
                r'(?:disclaim|exclude).*?all.*?warrant(?:y|ies)',
                r'without\s+warrant(?:y|ies)\s+of\s+any\s+kind',
            ],
            'severity': RiskSeverity.MEDIUM,
            'description': 'No warranties provided',
            'recommendation': 'Request specific warranties for critical aspects (e.g., compliance, ownership)'
        },
        {
            'type': 'price_increase',
            'patterns': [
                r'(?:may|can)\s+increase.*?price.*?(?:at\s+any\s+time|without\s+notice)',
                r'price.*?(?:subject\s+to\s+change|at.*?sole\s+discretion)',
            ],
            'severity': RiskSeverity.MEDIUM,
            'description': 'Unrestricted price increase rights',
            'recommendation': 'Cap price increases or require advance notice and right to terminate'
        },
        {
            'type': 'short_notice',
            'patterns': [
                r'(?:notice|notification).*?(?:less\s+than|under)\s+30\s+days',
                r'(?:7|seven|15|fifteen)\s+days?\s+notice',
            ],
            'severity': RiskSeverity.MEDIUM,
            'description': 'Short notice period requirement',
            'recommendation': 'Negotiate for at least 30-60 days notice for key obligations'
        }
    ]
    
    @staticmethod
    def audit_document(text: str, document_id: str) -> Dict:
        """
        Audit a document for risky clauses.
        
        Returns:
            Dict with findings, risk_score, and summary
        """
        findings = []
        text_lower = text.lower()
        
        for risk_def in RiskAuditor.RISK_PATTERNS:
            for pattern in risk_def['patterns']:
                matches = list(re.finditer(pattern, text_lower, re.IGNORECASE))
                
                for match in matches:
                    # Extract context around match
                    start = max(0, match.start() - 100)
                    end = min(len(text), match.end() + 100)
                    evidence = text[start:end].strip()
                    
                    # Clean up evidence
                    evidence = re.sub(r'\s+', ' ', evidence)
                    if start > 0:
                        evidence = "..." + evidence
                    if end < len(text):
                        evidence = evidence + "..."
                    
                    severity = risk_def['severity']
                    
                    # Special check for auto-renewal notice period
                    if risk_def['type'] == 'auto_renewal' and risk_def.get('check_notice_period'):
                        notice_pattern = r'(\d+)\s+days?\s+(?:notice|prior\s+notice|written\s+notice)'
                        notice_match = re.search(notice_pattern, text[max(0, match.start()-200):match.end()+200], re.IGNORECASE)
                        
                        if notice_match:
                            days = int(notice_match.group(1))
                            if days < 30:
                                severity = RiskSeverity.CRITICAL
                            elif days < 60:
                                severity = RiskSeverity.HIGH
                            else:
                                severity = RiskSeverity.MEDIUM
                            
                            evidence += f" [Notice period: {days} days]"
                    
                    # Try to determine page number (rough estimate)
                    # Assuming ~3000 chars per page
                    page = (match.start() // 3000) + 1
                    
                    finding = RiskFinding(
                        clause_type=risk_def['type'],
                        severity=severity,
                        description=risk_def['description'],
                        evidence=evidence,
                        document_id=document_id,
                        page=page,
                        recommendation=risk_def['recommendation']
                    )
                    
                    findings.append(finding)
                    
                    # Only report first match of each type to avoid duplicates
                    break
                
                if findings and findings[-1].clause_type == risk_def['type']:
                    break
        
        # Calculate risk score (0-100)
        severity_weights = {
            RiskSeverity.LOW: 10,
            RiskSeverity.MEDIUM: 25,
            RiskSeverity.HIGH: 50,
            RiskSeverity.CRITICAL: 100
        }
        
        if findings:
            total_weight = sum(severity_weights[f.severity] for f in findings)
            # Cap at 100 and scale
            risk_score = min(100, total_weight / len(findings) * 2)
        else:
            risk_score = 0.0
        
        # Generate summary
        if not findings:
            summary = "No significant risk indicators detected."
        else:
            critical_count = sum(1 for f in findings if f.severity == RiskSeverity.CRITICAL)
            high_count = sum(1 for f in findings if f.severity == RiskSeverity.HIGH)
            
            if critical_count > 0:
                summary = f"CRITICAL: {critical_count} critical risk(s) and {high_count} high risk(s) detected. Immediate review recommended."
            elif high_count > 0:
                summary = f"HIGH RISK: {high_count} high-risk clause(s) detected. Careful review recommended."
            else:
                summary = f"MODERATE: {len(findings)} risk indicator(s) detected. Review recommended."
        
        return {
            'findings': findings,
            'risk_score': risk_score,
            'summary': summary
        }


risk_auditor = RiskAuditor()
