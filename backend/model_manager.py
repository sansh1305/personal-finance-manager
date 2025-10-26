import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import os
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class KuveraModelManager:
    """Manager for the Kuvera-8B-qwen3 model"""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.model_name = "Akhil-Theerthala/Kuvera-8B-qwen3-v0.2.1"
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.is_loaded = False
        self.load_error = None
        
    def load_model(self):
        """Load the model and tokenizer"""
        try:
            logger.info(f"Loading Kuvera model on device: {self.device}")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            
            # Load model with appropriate settings
            if self.device == "cuda":
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    torch_dtype=torch.float16,  # Use half precision for memory efficiency
                    device_map="auto",
                    trust_remote_code=True
                )
            else:
                # For CPU, use float32 and smaller model if needed
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    torch_dtype=torch.float32,
                    trust_remote_code=True
                )
                self.model = self.model.to(self.device)
            
            self.is_loaded = True
            logger.info("Kuvera model loaded successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error loading Kuvera model: {e}")
            self.is_loaded = False
            self.load_error = str(e)
            return False
    
    def generate_response(self, user_message, user_context=None, max_new_tokens=200):
        """Generate a response using the Kuvera model"""
        if not self.is_loaded:
            if not self.load_model():
                # Fallback response if model fails to load
                return self._get_fallback_response(user_message, user_context)
        
        try:
            logger.info(f"Generating response for message: {user_message[:50]}...")
            response = self._generate_with_model(user_message, user_context, max_new_tokens)
            logger.info("Response generated successfully")
            return response
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            return self._get_fallback_response(user_message, user_context)
    
    def _generate_with_model(self, user_message, user_context, max_new_tokens):
        """Generate response using the actual model"""
        # Create system prompt with financial context
        system_prompt = self._create_system_prompt(user_context)
        
        # Format messages for the model
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        # Apply chat template
        inputs = self.tokenizer.apply_chat_template(
            messages,
            add_generation_prompt=True,
            tokenize=True,
            return_dict=True,
            return_tensors="pt",
        ).to(self.device)
        
        # Generate response
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=0.7,
                top_p=0.9,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
                eos_token_id=self.tokenizer.eos_token_id
            )
        
        # Decode response
        response = self.tokenizer.decode(
            outputs[0][inputs["input_ids"].shape[-1]:],
            skip_special_tokens=True
        )
        
        return response.strip()
    
    def _get_fallback_response(self, user_message, user_context):
        """Provide a fallback response when model is not available"""
        fallback_responses = [
            "I'm currently experiencing technical difficulties with my AI model. However, I can still help you with basic financial advice based on your data.",
            "I apologize, but I'm having trouble accessing my AI capabilities right now. Let me provide some general financial guidance based on your transaction history.",
            "I'm temporarily unable to use my advanced AI features, but I can still offer helpful financial insights based on your spending patterns."
        ]
        
        base_response = fallback_responses[0]
        
        if user_context:
            total_income = user_context.get('total_income', 0)
            total_expenses = user_context.get('total_expenses', 0)
            savings = user_context.get('savings', 0)
            
            if savings > 0:
                base_response += f" I can see you have ${savings:,.2f} in savings, which is great!"
            elif savings < 0:
                base_response += f" I notice you're spending ${abs(savings):,.2f} more than you're earning, which we should address."
            
            # Add expense category insights
            expense_categories = user_context.get('expense_categories', [])
            if expense_categories:
                top_category = expense_categories[0]
                base_response += f" Your largest expense category is {top_category['category']} at ${top_category['amount']:,.2f}."
        
        base_response += " Please try again in a few moments, or contact support if the issue persists."
        return base_response
    
    def _create_system_prompt(self, user_context):
        """Create a system prompt with user's financial context"""
        base_prompt = """You are Kuvera, an AI financial advisor specialized in personal finance management. You provide helpful, accurate, and personalized financial advice based on the user's actual financial data.

Key guidelines:
- Always base your advice on the user's actual financial data when available
- Be encouraging and supportive while being realistic
- Suggest specific, actionable steps
- Use the user's transaction history to identify patterns and opportunities
- Keep responses concise but informative
- Focus on practical financial advice
- If asked about non-financial topics, politely redirect to financial matters

"""
        
        if user_context:
            context_text = f"""
User's Financial Context:
Total Income: ${user_context.get('total_income', 0):,.2f}
Total Expenses: ${user_context.get('total_expenses', 0):,.2f}
Current Savings: ${user_context.get('savings', 0):,.2f}

Recent Transactions:
"""
            for transaction in user_context.get('recent_transactions', [])[:5]:
                context_text += f"- {transaction['type']}: ${transaction['amount']:.2f} ({transaction['category']}) - {transaction.get('description', 'No description')}\n"
            
            context_text += "\nTop Expense Categories:\n"
            for category in user_context.get('expense_categories', [])[:5]:
                context_text += f"- {category['category']}: ${category['amount']:.2f}\n"
            
            base_prompt += context_text
        
        return base_prompt
    
    def get_model_info(self):
        """Get information about the loaded model"""
        return {
            "model_name": self.model_name,
            "device": self.device,
            "is_loaded": self.is_loaded,
            "cuda_available": torch.cuda.is_available(),
            "load_error": self.load_error
        }

# Global model manager instance
kuvera_model = KuveraModelManager()
