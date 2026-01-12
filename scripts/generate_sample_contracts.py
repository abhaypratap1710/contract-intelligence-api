#!/usr/bin/env python3
"""
Generate sample contract PDFs for testing.
Uses reportlab to create simple PDFs from text.
"""

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    print("reportlab not installed. Install with: pip install reportlab")

from pathlib import Path


# Sample NDA content
NDA_TEXT = """
NON-DISCLOSURE AGREEMENT

This Non-Disclosure Agreement (the "Agreement") is entered into as of January 15, 2024 (the "Effective Date") by and between:

TechCorp Inc., a Delaware corporation ("Disclosing Party"), and InnovateLabs LLC, a California limited liability company ("Receiving Party").

1. CONFIDENTIAL INFORMATION

The Disclosing Party agrees to disclose, and the Receiving Party agrees to receive, certain confidential and proprietary information related to software development, business strategies, and technical specifications.

2. OBLIGATIONS

The Receiving Party agrees to:
(a) Hold all Confidential Information in strict confidence
(b) Not disclose Confidential Information to any third parties without prior written consent
(c) Use Confidential Information solely for the purpose of evaluating a potential business relationship

3. TERM

This Agreement shall remain in effect for a period of 5 years from the Effective Date. The confidentiality obligations shall survive for 7 years following termination.

4. AUTO-RENEWAL

This Agreement will automatically renew for successive one-year terms unless either party provides written notice of non-renewal at least 15 days prior to the end of the then-current term.

5. INDEMNIFICATION

Each party agrees to indemnify, defend, and hold harmless the other party from and against any and all claims, damages, liabilities, costs, and expenses arising from any breach of this Agreement.

6. LIABILITY

IN NO EVENT SHALL EITHER PARTY'S LIABILITY UNDER THIS AGREEMENT EXCEED $100,000 USD. This liability cap shall not apply to breaches of confidentiality or intellectual property rights.

7. GOVERNING LAW

This Agreement shall be governed by and construed in accordance with the laws of the State of Delaware, without regard to its conflict of law provisions.

8. TERMINATION

Either party may terminate this Agreement upon 30 days written notice to the other party. Upon termination, the Receiving Party shall return or destroy all Confidential Information.

9. ENTIRE AGREEMENT

This Agreement constitutes the entire agreement between the parties and supersedes all prior negotiations, understandings, and agreements.


SIGNATURES:

For TechCorp Inc.:
_______________________
John Smith, Chief Executive Officer
Date: January 15, 2024

For InnovateLabs LLC:
_______________________
Sarah Johnson, Managing Director  
Date: January 15, 2024
"""


# Sample MSA content
MSA_TEXT = """
MASTER SERVICES AGREEMENT

This Master Services Agreement (the "Agreement") is made and entered into effective as of February 1, 2024 (the "Effective Date"), by and between:

GlobalSoft Solutions Inc., a New York corporation with offices at 123 Tech Street, New York, NY 10001 ("Provider"), and Enterprise Systems Corp., a Texas corporation with offices at 456 Business Ave, Austin, TX 78701 ("Client").

RECITALS

WHEREAS, Provider offers software development and consulting services; and
WHEREAS, Client desires to engage Provider to perform such services;

NOW, THEREFORE, in consideration of the mutual covenants contained herein, the parties agree as follows:

1. SERVICES

Provider shall provide software development, system integration, and technical consulting services as specified in individual Statements of Work ("SOW"). Each SOW shall be governed by the terms of this Agreement.

2. TERM AND TERMINATION

2.1 Initial Term: This Agreement shall commence on the Effective Date and continue for an initial term of 2 years.

2.2 Automatic Renewal: Upon expiration of the initial term, this Agreement shall automatically renew for successive one-year periods unless either party provides written notice of non-renewal at least 90 days prior to the end of the then-current term.

2.3 Termination for Convenience: Either party may terminate this Agreement without cause upon 60 days prior written notice.

2.4 Termination for Cause: Either party may terminate immediately upon written notice if the other party materially breaches this Agreement and fails to cure such breach within 30 days.

3. FEES AND PAYMENT TERMS

3.1 Fees: Client shall pay Provider the fees set forth in each SOW. Standard hourly rates range from $150 to $300 per hour depending on resource level.

3.2 Payment Terms: Invoices are due within 30 days of receipt. Late payments shall accrue interest at 1.5% per month.

3.3 Price Adjustments: Provider may increase fees upon 90 days written notice, provided that increases shall not exceed 10% annually.

4. INTELLECTUAL PROPERTY

4.1 Client IP: All intellectual property developed specifically for Client under this Agreement shall be the sole property of Client.

4.2 Provider Background IP: Provider retains all rights to its pre-existing tools, methodologies, and frameworks.

4.3 Work for Hire: All work product created by Provider under this Agreement shall be deemed "work made for hire" under U.S. copyright law.

5. CONFIDENTIALITY

Both parties agree to maintain in confidence all proprietary and confidential information disclosed during the term of this Agreement. Such obligations shall survive for 5 years after termination.

6. WARRANTIES

6.1 Provider Warranties: Provider warrants that services will be performed in a professional and workmanlike manner consistent with industry standards.

6.2 DISCLAIMER: EXCEPT AS EXPRESSLY SET FORTH HEREIN, PROVIDER MAKES NO WARRANTIES, EXPRESS OR IMPLIED, INCLUDING WITHOUT LIMITATION ANY IMPLIED WARRANTIES OF MERCHANTABILITY OR FITNESS FOR A PARTICULAR PURPOSE.

7. INDEMNIFICATION

7.1 Provider Indemnity: Provider shall indemnify and hold harmless Client from any claims arising from Provider's negligence or willful misconduct.

7.2 Client Indemnity: Client shall indemnify Provider from claims arising from Client's use of deliverables in violation of applicable law.

8. LIMITATION OF LIABILITY

8.1 Liability Cap: EXCEPT FOR BREACHES OF CONFIDENTIALITY OR INTELLECTUAL PROPERTY RIGHTS, NEITHER PARTY'S AGGREGATE LIABILITY SHALL EXCEED THE FEES PAID BY CLIENT IN THE 12 MONTHS PRECEDING THE CLAIM.

8.2 Consequential Damages: IN NO EVENT SHALL EITHER PARTY BE LIABLE FOR INDIRECT, INCIDENTAL, SPECIAL, OR CONSEQUENTIAL DAMAGES.

9. INSURANCE

Provider shall maintain commercial general liability insurance with minimum coverage of $2,000,000 per occurrence and professional liability insurance of $1,000,000 per claim.

10. GOVERNING LAW AND DISPUTES

10.1 Governing Law: This Agreement shall be governed by the laws of the State of New York without regard to conflict of law principles.

10.2 Dispute Resolution: Any disputes shall first be subject to good faith negotiation. If unresolved within 30 days, disputes shall be resolved through binding arbitration in New York, NY under the rules of the American Arbitration Association.

11. GENERAL PROVISIONS

11.1 Assignment: Neither party may assign this Agreement without the prior written consent of the other party.

11.2 Force Majeure: Neither party shall be liable for delays or failures due to causes beyond its reasonable control.

11.3 Entire Agreement: This Agreement constitutes the entire agreement and supersedes all prior agreements and understandings.

11.4 Amendments: This Agreement may only be modified by written amendment signed by both parties.

11.5 Severability: If any provision is found unenforceable, the remaining provisions shall remain in full effect.


IN WITNESS WHEREOF, the parties have executed this Agreement as of the Effective Date.

GLOBALSSOFT SOLUTIONS INC.

By: _______________________
Name: Michael Chen
Title: President
Date: February 1, 2024


ENTERPRISE SYSTEMS CORP.

By: _______________________
Name: Jennifer Williams
Title: Chief Technology Officer
Date: February 1, 2024
"""


# Sample SaaS Agreement
SAAS_TEXT = """
SOFTWARE AS A SERVICE AGREEMENT

This Software as a Service Agreement ("Agreement") is entered into as of March 10, 2024 ("Effective Date") between:

CloudApps Inc., a California corporation ("Provider" or "CloudApps"), and Business Solutions Ltd., a United Kingdom company ("Customer").

1. SERVICE DESCRIPTION

Provider agrees to provide Customer with access to its cloud-based project management software platform (the "Service") as described at www.cloudapps.example.com.

2. SUBSCRIPTION TERM

2.1 Initial Term: The initial subscription term shall be 12 months commencing on the Effective Date.

2.2 Automatic Renewal: This Agreement will automatically renew for additional 12-month periods unless either party provides notice of non-renewal at least 60 days before the end of the current term.

3. FEES AND PAYMENT

3.1 Subscription Fees: Customer shall pay annual subscription fees of $15,000 for up to 50 users.

3.2 Additional Users: Additional users may be added at $300 per user per year.

3.3 Price Changes: Provider reserves the right to modify subscription fees at any time, effective upon renewal. Provider will provide at least 30 days notice of any fee changes.

3.4 Payment: All fees are due in advance and payable within 15 days of invoice.

4. SERVICE LEVEL AGREEMENT

4.1 Uptime: Provider shall use commercially reasonable efforts to maintain 99.5% uptime excluding scheduled maintenance.

4.2 Support: Provider will provide email support during business hours (9 AM - 5 PM Pacific Time, Monday-Friday).

5. DATA AND SECURITY

5.1 Customer Data: Customer retains all rights to data uploaded to the Service. Provider shall not access Customer data except as necessary to provide the Service or as required by law.

5.2 Security: Provider implements industry-standard security measures including encryption, access controls, and regular security audits.

5.3 Data Breach: Provider shall notify Customer within 48 hours of discovering any unauthorized access to Customer data.

6. TERMINATION

6.1 Termination for Convenience: Customer may terminate upon 30 days written notice, but shall remain liable for all fees through the end of the then-current term.

6.2 Termination for Breach: Either party may terminate immediately if the other party materially breaches and fails to cure within 15 days of written notice.

6.3 Termination by Provider: Provider may suspend or terminate Service immediately for non-payment or violation of acceptable use policies.

7. WARRANTIES AND DISCLAIMERS

7.1 Service Warranty: Provider warrants that the Service will substantially conform to its published documentation.

7.2 DISCLAIMER: EXCEPT AS EXPRESSLY PROVIDED HEREIN, THE SERVICE IS PROVIDED "AS IS" WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, OR NON-INFRINGEMENT.

8. LIMITATION OF LIABILITY

8.1 UNLIMITED LIABILITY: PROVIDER'S LIABILITY UNDER THIS AGREEMENT IS UNLIMITED FOR CLAIMS RELATING TO DATA BREACHES, GROSS NEGLIGENCE, OR WILLFUL MISCONDUCT.

8.2 Other Claims: For all other claims, Provider's liability is limited to the fees paid by Customer in the 12 months preceding the claim.

9. INDEMNIFICATION

9.1 Provider Indemnity: Provider shall defend, indemnify, and hold harmless Customer against any third-party claims that the Service infringes any intellectual property rights.

9.2 Customer Indemnity: Customer shall defend and indemnify Provider against claims arising from Customer's use of the Service in violation of this Agreement or applicable law.

10. CONFIDENTIALITY

Both parties agree to maintain confidentiality of proprietary information for an indefinite period following termination of this Agreement.

11. GENERAL PROVISIONS

11.1 Governing Law: This Agreement shall be governed by the laws of the State of California.

11.2 Export Compliance: Customer agrees to comply with all applicable export control laws.

11.3 Entire Agreement: This Agreement is the complete agreement between the parties.


ACCEPTED AND AGREED:

CLOUDAPPS INC.

Signature: _______________________
Name: David Park
Title: Vice President, Sales
Date: March 10, 2024


BUSINESS SOLUTIONS LTD.

Signature: _______________________
Name: Emma Thompson  
Title: Operations Director
Date: March 10, 2024
"""


def create_pdf(filename: str, title: str, content: str):
    """Create a PDF from text content."""
    if not REPORTLAB_AVAILABLE:
        print(f"Cannot create {filename} - reportlab not available")
        return False
    
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=18,
    )
    
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Justify', alignment=TA_JUSTIFY))
    
    story = []
    
    # Add title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor='black',
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    story.append(Paragraph(title, title_style))
    story.append(Spacer(1, 0.2 * inch))
    
    # Add content
    for paragraph in content.strip().split('\n\n'):
        if paragraph.strip():
            # Check if this is a heading (all caps or starts with number)
            if paragraph.strip().isupper() or (len(paragraph) < 50 and paragraph[0].isdigit()):
                p = Paragraph(paragraph.strip(), styles['Heading2'])
            else:
                p = Paragraph(paragraph.strip().replace('\n', '<br/>'), styles['Justify'])
            story.append(p)
            story.append(Spacer(1, 0.1 * inch))
    
    doc.build(story)
    print(f"✓ Created {filename}")
    return True


def main():
    """Generate all sample PDFs."""
    output_dir = Path("sample_contracts")
    output_dir.mkdir(exist_ok=True)
    
    print("Generating sample contract PDFs...")
    print()
    
    create_pdf(
        str(output_dir / "sample_nda.pdf"),
        "Non-Disclosure Agreement",
        NDA_TEXT
    )
    
    create_pdf(
        str(output_dir / "sample_msa.pdf"),
        "Master Services Agreement",
        MSA_TEXT
    )
    
    create_pdf(
        str(output_dir / "sample_saas.pdf"),
        "Software as a Service Agreement",
        SAAS_TEXT
    )
    
    print()
    print("✅ All sample contracts generated!")
    print(f"   Location: {output_dir}/")


if __name__ == "__main__":
    main()
