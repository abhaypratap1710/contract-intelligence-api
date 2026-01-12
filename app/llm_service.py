import json
import logging
from typing import Dict, Any, Optional
import re

from app.config import settings

logger = logging.getLogger(__name__)

# Check if Gemini is available
GEMINI_AVAILABLE = bool(settings.gemini_api_key)

if GEMINI_AVAILABLE:
    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.gemini_api_key)
        model = genai.GenerativeModel('gemini-pro')
    except Exception as e:
        logger.warning(f"Gemini not available: {e}")
        GEMINI_AVAILABLE = False


class LLMService:
    """Service for LLM-powered extraction and question answering."""
    
    @staticmethod
    def extract_fields(text: str, document_id: str) -> Dict[str, Any]:
        """
        Extract structured fields from contract text.
        Falls back to rule-based extraction if LLM unavailable.
        """
        if GEMINI_AVAILABLE:
            return LLMService._extract_with_llm(text, document_id)
        else:
            return LLMService._extract_with_rules(text, document_id)
    
    @staticmethod
    def _extract_with_llm(text: str, document_id: str) -> Dict[str, Any]:
        """Extract fields using Google Gemini."""
        try:
            # Truncate text if too long (keep first 30000 chars for context)
            text_sample = text[:30000]
            
            prompt = f"""You are a contract analysis expert. Extract structured data from contracts accurately. Always respond with valid JSON.

Extract the following fields from this contract in JSON format:

Contract text:
{text_sample}

Extract these fields (use null if not found):
- parties: array of {{name, role}} objects
- effective_date: date when contract becomes effective
- term: contract duration/term
- governing_law: jurisdiction/governing law
- payment_terms: payment terms and conditions
- termination: termination clauses
- auto_renewal: automatic renewal terms
- confidentiality: confidentiality provisions
- indemnity: indemnification clauses
- liability_cap: {{amount, currency, description}} or null
- signatories: array of {{name, title}} objects

Respond ONLY with valid JSON matching this structure."""

            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.1,
                    max_output_tokens=2048,
                )
            )
            
            result_text = response.text.strip()
            
            # Try to extract JSON from markdown code blocks if present
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            extracted = json.loads(result_text)
            extracted['document_id'] = document_id
            
            return extracted
            
        except Exception as e:
            logger.error(f"LLM extraction failed: {e}, falling back to rules")
            return LLMService._extract_with_rules(text, document_id)
    
    @staticmethod
    def _extract_with_rules(text: str, document_id: str) -> Dict[str, Any]:
        """Rule-based extraction as fallback."""
        extracted = {
            'document_id': document_id,
            'parties': [],
            'effective_date': None,
            'term': None,
            'governing_law': None,
            'payment_terms': None,
            'termination': None,
            'auto_renewal': None,
            'confidentiality': None,
            'indemnity': None,
            'liability_cap': None,
            'signatories': []
        }
        
        text_lower = text.lower()
        
        # Extract effective date
        date_patterns = [
            r'effective date[:\s]+([A-Za-z]+ \d{1,2},? \d{4})',
            r'dated as of ([A-Za-z]+ \d{1,2},? \d{4})',
            r'this agreement is effective ([A-Za-z]+ \d{1,2},? \d{4})'
        ]
        for pattern in date_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                extracted['effective_date'] = match.group(1)
                break
        
        # Extract term
        term_patterns = [
            r'term of (\d+ (?:year|month|day)s?)',
            r'period of (\d+ (?:year|month|day)s?)',
            r'for a period of ([^.]+)'
        ]
        for pattern in term_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                extracted['term'] = match.group(1).strip()
                break
        
        # Extract governing law
        gov_patterns = [
            r'governed by the laws? of ([^.,\n]+)',
            r'laws of ([A-Za-z\s]+) shall govern',
            r'jurisdiction[:\s]+([^.,\n]+)'
        ]
        for pattern in gov_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                extracted['governing_law'] = match.group(1).strip()
                break
        
        # Extract parties (simple heuristic)
        party_patterns = [
            r'between ([A-Z][A-Za-z\s&,]+?) \("?([A-Za-z]+)"?\) and ([A-Z][A-Za-z\s&,]+?) \("?([A-Za-z]+)"?\)',
            r'by and between ([A-Z][A-Za-z\s&,]+?) and ([A-Z][A-Za-z\s&,]+?)[,\(]'
        ]
        for pattern in party_patterns:
            match = re.search(pattern, text)
            if match:
                groups = match.groups()
                if len(groups) >= 2:
                    extracted['parties'] = [
                        {'name': groups[0].strip(), 'role': 'Party 1'},
                        {'name': groups[1].strip() if len(groups) > 1 else '', 'role': 'Party 2'}
                    ]
                break
        
        # Check for auto-renewal
        if 'automatic renewal' in text_lower or 'auto-renewal' in text_lower or 'automatically renew' in text_lower:
            # Extract the sentence
            for sentence in text.split('.'):
                if 'renew' in sentence.lower() and 'automatic' in sentence.lower():
                    extracted['auto_renewal'] = sentence.strip()
                    break
        
        # Check for liability cap
        liability_patterns = [
            r'liability.*?(?:limited to|not exceed|cap of).*?\$?([\d,]+)',
            r'damages.*?(?:limited to|not exceed).*?\$?([\d,]+)'
        ]
        for pattern in liability_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                amount_str = match.group(1).replace(',', '')
                try:
                    extracted['liability_cap'] = {
                        'amount': float(amount_str),
                        'currency': 'USD',
                        'description': match.group(0)[:200]
                    }
                except ValueError:
                    pass
                break
        
        return extracted
    
    @staticmethod
    def answer_question(question: str, context_chunks: list) -> tuple[str, float]:
        """
        Answer a question based on retrieved context.
        
        Returns:
            (answer, confidence_score)
        """
        if not context_chunks:
            return "No relevant information found in the documents.", 0.0
        
        # Combine context
        context = "\n\n".join([chunk['text'] for chunk in context_chunks[:5]])
        
        if GEMINI_AVAILABLE:
            return LLMService._answer_with_llm(question, context)
        else:
            return LLMService._answer_with_simple_search(question, context_chunks)
    
    @staticmethod
    def _answer_with_llm(question: str, context: str) -> tuple[str, float]:
        """Answer question using Google Gemini."""
        try:
            prompt = f"""You are a contract analysis assistant. Answer questions based only on the provided context. Be concise and accurate.

Based on the following contract excerpts, answer the question. If the answer is not in the provided context, say so.

Context:
{context}

Question: {question}

Answer:"""

            response = model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.3,
                    max_output_tokens=500,
                )
            )
            
            answer = response.text.strip()
            confidence = 0.8  # Could be improved with more sophisticated scoring
            
            return answer, confidence
            
        except Exception as e:
            logger.error(f"LLM answer generation failed: {e}")
            return "Error generating answer. Please try again.", 0.0
    
    @staticmethod
    def _answer_with_simple_search(question: str, context_chunks: list) -> tuple[str, float]:
        """Simple keyword-based answer as fallback."""
        # Find most relevant chunk
        question_lower = question.lower()
        keywords = set(question_lower.split()) - {'the', 'is', 'what', 'when', 'where', 'how', 'who', 'a', 'an'}
        
        best_chunk = None
        best_score = 0
        
        for chunk in context_chunks[:5]:
            text_lower = chunk['text'].lower()
            score = sum(1 for kw in keywords if kw in text_lower)
            if score > best_score:
                best_score = score
                best_chunk = chunk
        
        if best_chunk:
            # Return a snippet of the most relevant chunk
            text = best_chunk['text']
            if len(text) > 500:
                text = text[:500] + "..."
            return f"Relevant excerpt: {text}", 0.5
        
        return "No relevant information found.", 0.0


llm_service = LLMService()
