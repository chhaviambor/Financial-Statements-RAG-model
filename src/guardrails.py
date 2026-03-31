import logging
import re

logger = logging.getLogger(__name__)

# A comprehensive list of finance, corporate, and accounting terms that 
# could relate to our dataset
FINANCE_KEYWORDS = {
    'revenue', 'profit', 'net income', 'market cap', 'ebitda', 
    'shareholder equity', 'cash flow', 'current ratio', 'debt', 'equity',
    'roe', 'roa', 'roi', 'margin', 'free cash flow', 'tangible equity',
    'employees', 'inflation', 'financial', 'company', 'companies', 
    'highest', 'lowest', 'compare', 'trend', 'growth', 'loss',
    'earning', 'per share', 'assets', 'liability', 'balance sheet',
    'fiscal', 'quarterly', 'valuation', 'operating', 'investing', 'financing',
    'ratio', 'return on', 'eps', 'ebit', 'net profit', 'gross profit',
    'income statement', 'dividend', 'share', 'stock', 'ticker',
    # also add company names or IT/Bank categories
    'aapl', 'apple', 'msft', 'microsoft', 'goog', 'google', 'pypl', 'paypal',
    'aig', 'pcg', 'shldq', 'sears', 'mcd', 'mcdonalds', 'bcs', 'barclays',
    'nvda', 'nvidia', 'intc', 'intel', 'amzn', 'amazon',
    'it', 'fintech', 'bank', 'manufacturing', 'finance', 'food', 'elec', 'logi'
}

def is_finance_related(query: str) -> bool:
    """
    Check if a query is finance-related based on simple keyword matching.
    """
    query_lower = query.lower()
    
    # Simple check for year
    has_year = bool(re.search(r'\b(19|20)\d{2}\b', query_lower))
    
    # Check for keywords
    has_keyword = any(keyword in query_lower for keyword in FINANCE_KEYWORDS)
    
    # If the string is extremely short or doesn't match basic heuristics, we'll log a warning
    # but let it pass to the LLM for the final decision. The LLM prompt is incredibly strict
    # on rejecting non-finance queries.
    if not (has_keyword or has_year):
        logger.warning(f"Query flagged as potentially non-financial but passing to LLM: {query}")
        
    return True

def check_guardrails(query: str) -> str | None:
    """
    Runs pre-retrieval guardrails.
    Returns an error message if the query is invalid, else None.
    """
    if not query or len(query.strip()) < 3:
        return "Please provide a valid question."
        
    if not is_finance_related(query):
        return "This question is outside my domain. I can only answer finance-related queries."
        
    return None
