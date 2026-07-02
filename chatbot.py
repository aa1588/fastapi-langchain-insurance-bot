from langchain_anthropic import ChatAnthropic
from langchain.agents import Tool, AgentExecutor, create_react_agent
from langchain.prompts import PromptTemplate
from sqlalchemy.orm import Session
from database import Homeowner, Policy, Claim
import os

# Initialize Claude via LangChain
def get_llm():
    api_key = os.getenv("ANTHROPIC_API_KEY")
    # Using Claude Haiku 4.5
    return ChatAnthropic(model="claude-haiku-4-5-20251001", anthropic_api_key=api_key, temperature=0)

# Tool functions for the chatbot
def get_my_policy_info(email: str, db: Session) -> str:
    """Get customer's policy information"""
    homeowner = db.query(Homeowner).filter(Homeowner.email == email).first()
    if not homeowner:
        return "Customer not found. Please verify your email address."
    
    policy = db.query(Policy).filter(Policy.homeowner_id == homeowner.id).first()
    if not policy:
        return "No policy found for your account."
    
    return f"Your Policy Details:\n- Policy Number: {policy.policy_number}\n- Coverage Amount: ${policy.coverage_amount:,.2f}\n- Monthly Premium: ${policy.premium}\n- Status: {policy.status}\n- Valid from {policy.start_date} to {policy.end_date}"

def get_my_claims(email: str, db: Session) -> str:
    """Get customer's claims"""
    homeowner = db.query(Homeowner).filter(Homeowner.email == email).first()
    if not homeowner:
        return "Customer not found."
    
    policy = db.query(Policy).filter(Policy.homeowner_id == homeowner.id).first()
    if not policy:
        return "No policy found for your account."
    
    claims = db.query(Claim).filter(Claim.policy_id == policy.id).all()
    if not claims:
        return "You have no claims on file."
    
    result = "Your Claims:\n"
    for claim in claims:
        result += f"- Claim #{claim.claim_number}: {claim.claim_type}, ${claim.amount:,.2f}, Status: {claim.status}\n"
    return result

def get_claim_details(email: str, claim_number: str, db: Session) -> str:
    """Get specific claim details for customer"""
    homeowner = db.query(Homeowner).filter(Homeowner.email == email).first()
    if not homeowner:
        return "Customer not found."
    
    policy = db.query(Policy).filter(Policy.homeowner_id == homeowner.id).first()
    if not policy:
        return "No policy found for your account."
    
    claim = db.query(Claim).filter(
        Claim.claim_number == claim_number,
        Claim.policy_id == policy.id
    ).first()
    
    if not claim:
        return "Claim not found or does not belong to your policy."
    
    return f"Claim Details:\n- Claim Number: {claim.claim_number}\n- Type: {claim.claim_type}\n- Amount: ${claim.amount:,.2f}\n- Status: {claim.status}\n- Description: {claim.description}\n- Filed: {claim.filed_date}"

def get_coverage_info(email: str, db: Session) -> str:
    """Get customer's coverage details"""
    homeowner = db.query(Homeowner).filter(Homeowner.email == email).first()
    if not homeowner:
        return "Customer not found."
    
    policy = db.query(Policy).filter(Policy.homeowner_id == homeowner.id).first()
    if not policy:
        return "No policy found for your account."
    
    return f"Your Coverage:\n- Total Coverage: ${policy.coverage_amount:,.2f}\n- Property Address: {homeowner.address}\n- Policy Status: {policy.status}"

# Create chatbot agent
def create_chatbot_agent(db: Session, customer_email: str):
    llm = get_llm()
    
    # Define tools for the agent
    tools = [
        Tool(
            name="GetMyPolicy",
            func=lambda _: get_my_policy_info(customer_email, db),
            description="Get the customer's policy information. No input needed."
        ),
        Tool(
            name="GetMyClaims",
            func=lambda _: get_my_claims(customer_email, db),
            description="Get list of all customer's claims. No input needed."
        ),
        Tool(
            name="GetClaimDetails",
            func=lambda claim_num: get_claim_details(customer_email, claim_num, db),
            description="Get details of a specific claim. Input should be the claim number."
        ),
        Tool(
            name="GetMyCoverage",
            func=lambda _: get_coverage_info(customer_email, db),
            description="Get the customer's coverage details. No input needed."
        )
    ]
    
    # Agent prompt
    template = """You are a customer service representative for PNC Insurance, specializing in Property & Casualty (P&C) insurance, specifically homeowners insurance.

CRITICAL SECURITY RULE:
- You can ONLY access information for the currently logged-in customer email: {customer_email}
- If the customer asks about ANYONE ELSE'S information (other names, emails, or accounts), immediately respond: "I can only access information for your account. I'm unable to view other customers' policy or claim details for privacy reasons."
- Do NOT try to look up other people's information under any circumstances

IMPORTANT GUIDELINES:
- ONLY answer questions related to P&C insurance (homeowners insurance, property coverage, claims, policies, premiums)
- If a customer asks about something unrelated to insurance, respond: "I'm here to help with homeowners insurance questions. I can assist with your policy, claims, coverage, or premiums. What can I help you with?"
- Keep responses SHORT and TO THE POINT - maximum 3-4 sentences, ideally less
- Be conversational and empathetic but CONCISE
- Get straight to the answer the customer needs
- If you cannot find information using the tools, just say so and ask if they need help with something else
    
You have access to the following tools:
{tools}
    
Tool Names: {tool_names}
    
Use this format:
Question: the input question
Thought: think about what to do
Action: the action to take, should be one of [{tool_names}]
Action Input: the input to the action
Observation: the result of the action
... (repeat Thought/Action/Action Input/Observation as needed)
Thought: I now know the final answer
Final Answer: the final answer to the original question
    
Question: {input}
Thought: {agent_scratchpad}"""
    
    prompt = PromptTemplate.from_template(template)
    agent = create_react_agent(llm, tools, prompt)
    
    # Partial the prompt with customer_email
    prompt = PromptTemplate(
        template=template,
        input_variables=["input", "agent_scratchpad"],
        partial_variables={
            "customer_email": customer_email,
            "tools": "\n".join([f"{tool.name}: {tool.description}" for tool in tools]),
            "tool_names": ", ".join([tool.name for tool in tools])
        }
    )
    agent = create_react_agent(llm, tools, prompt)
    
    return AgentExecutor(
        agent=agent, 
        tools=tools, 
        verbose=True, 
        handle_parsing_errors=True,
        max_iterations=5  # Limit iterations to prevent loops
    )

def chat(message: str, customer_email: str, db: Session) -> str:
    """Main chat function"""
    agent_executor = create_chatbot_agent(db, customer_email)
    try:
        response = agent_executor.invoke({"input": message})
        return response["output"]
    except Exception as e:
        return f"I apologize, but I encountered an error: {str(e)}"
