import streamlit as st
import re

st.title("AI Harassment Detector")
st.markdown("### Detect Bullying, Harassment, Fraud, and Safe Messages")

# Bullying/Toxic keywords
bully_keywords = [
    'stupid', 'idiot', 'dumb', 'loser', 'worthless', 'pathetic', 'ugly', 'fat',
    'hate you', 'kill yourself', 'die', 'nobody likes you', 'waste of space',
    'retard', 'moron', 'freak', 'weirdo', 'disgusting', 'trash', 'garbage',
    'shut up', 'go away', 'leave me alone', 'annoying', 'stupid bitch',
    'piece of shit', 'fuck you', 'fuck off', 'asshole', 'bastard', 'slut', 'whore'
]

# Fraud detection keywords
fraud_keywords = [
    'click here', 'urgent', 'verify your account', 'suspended', 'confirm your identity',
    'prize', 'winner', 'lottery', 'inheritance', 'nigerian prince', 'bank account',
    'credit card', 'social security', 'password', 'pin', 'claim your', 'act now',
    'limited time', 'free money', 'cash prize', 'wire transfer', 'bitcoin', 'crypto',
    'investment opportunity', 'guaranteed return', 'risk-free', 'double your money'
]

# Harassment/Creepy words detection
harassment_keywords = [
    'sexy', 'hot body', 'send pics', 'send nudes', 'wanna hook up', 'dtf', 'netflix and chill',
    'come over', 'alone tonight', 'what are you wearing', 'undress', 'strip', 'naked',
    'bedroom', 'horny', 'turn me on', 'seduce', 'flirt', 'kiss me', 'touch you',
    'stalking', 'following you', 'watching you', 'obsessed with you', 'can\'t stop thinking',
    'you\'re mine', 'belong to me', 'won\'t leave you alone', 'know where you live',
    'creep', 'perv', 'sleazy', 'inappropriate', 'uncomfortable', 'boundaries',
    'age/sex/location', 'asl', 'private chat', 'secret between us', 'don\'t tell anyone',
    'meet in person', 'come to my place', 'get in my car', 'run away with me',
    'sugar daddy', 'sugar baby', 'pay for your time', 'compensated dating',
    'explicit', 'nsfw', 'adult content', 'x-rated', '18+', 'mature content'
]

def detect_bully(text):
    """Check if text contains bullying/toxic content"""
    text_lower = text.lower()
    bully_score = 0
    matched_keywords = []
    
    # Check for bully keywords
    for keyword in bully_keywords:
        if keyword in text_lower:
            bully_score += 1
            matched_keywords.append(keyword)
    
    # Check for aggressive patterns
    if re.search(r'\b(hate|despise|loathe)\s+(you|him|her|them)', text_lower):
        bully_score += 1
    if re.search(r'\b(kill|hurt|harm)\s+(yourself|you)', text_lower):
        bully_score += 2
    
    return bully_score, matched_keywords

def detect_fraud(text):
    """Check if text contains fraud indicators"""
    text_lower = text.lower()
    fraud_score = 0
    
    # Check for fraud keywords
    for keyword in fraud_keywords:
        if keyword in text_lower:
            fraud_score += 1
    
    # Check for suspicious patterns
    if re.search(r'\b\d{16}\b', text):  # Credit card pattern
        fraud_score += 2
    if re.search(r'\b\d{3}-\d{2}-\d{4}\b', text):  # SSN pattern
        fraud_score += 2
    if re.search(r'http[s]?://(?:[a-zA-Z]|[0-9]|[$-_@.&+]|[!*\\(\\),]|(?:%[0-9a-fA-F][0-9a-fA-F]))+', text):
        fraud_score += 1  # Contains URL
    
    return fraud_score

def detect_harassment(text):
    """Check if text contains harassment/creepy content"""
    text_lower = text.lower()
    harassment_score = 0
    matched_keywords = []
    
    # Check for harassment keywords
    for keyword in harassment_keywords:
        if keyword in text_lower:
            harassment_score += 1
            matched_keywords.append(keyword)
    
    # Check for creepy patterns
    if re.search(r'\b(sexy|hot|beautiful)\s+(girl|boy|woman|man|lady)', text_lower):
        harassment_score += 1
    if re.search(r'\b(send|show)\s+(me|pics|pictures|photos)', text_lower):
        harassment_score += 2
    if re.search(r'\b(meet|come)\s+(me|over|tonight|alone)', text_lower):
        harassment_score += 1
    
    return harassment_score, matched_keywords

def classify_message(text):
    """Classify message into bully, harassment, fraud, or safe"""
    if not text.strip():
        return "safe", 0.0, "No text provided"
    
    # Check for harassment first (highest priority for creepy content)
    harassment_score, harassment_matches = detect_harassment(text)
    if harassment_score >= 2:
        confidence = min(0.95, 0.65 + (harassment_score * 0.08))
        keywords_str = ", ".join(harassment_matches[:3])  # Show first 3 matches
        return "harassment", confidence, f"Inappropriate/creepy content detected: {keywords_str}"
    
    # Check for bullying/toxicity
    bully_score, bully_matches = detect_bully(text)
    if bully_score >= 2:
        confidence = min(0.95, 0.65 + (bully_score * 0.08))
        keywords_str = ", ".join(bully_matches[:3])
        return "bully", confidence, f"Toxic/bullying content detected: {keywords_str}"
    
    # Check for fraud
    fraud_score = detect_fraud(text)
    if fraud_score >= 2:
        confidence = min(0.95, 0.6 + (fraud_score * 0.1))
        return "fraud", confidence, "Potential fraud/scam detected"
    
    # Classification logic with priority order (lower thresholds)
    if harassment_score >= 1:
        return "harassment", 0.75, "Potentially inappropriate content detected"
    elif bully_score >= 1:
        return "bully", 0.70, "Potentially toxic content detected"
    elif fraud_score >= 1:
        return "fraud", 0.70, "Suspicious content detected"
    else:
        return "safe", 0.95, "Message appears safe"

# UI
text = st.text_area("Enter a message to analyze:", height=150, placeholder="Type or paste text here...")

if st.button("🔍 Analyze Message", type="primary"):
    if text:
        with st.spinner("Analyzing..."):
            category, confidence, reason = classify_message(text)
            
            # Display results
            st.markdown("---")
            st.subheader("Analysis Results")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("Category", category.upper())
            with col2:
                st.metric("Confidence", f"{confidence:.1%}")
            
            # Color-coded message
            if category == "harassment":
                st.error(f"🔞 **HARASSMENT DETECTED**\n\n{reason}")
                st.warning("This message contains inappropriate, creepy, or sexually suggestive content.")
            elif category == "bully":
                st.error(f"⚠️ **BULLYING DETECTED**\n\n{reason}")
                st.warning("This message contains harmful or toxic content.")
            elif category == "fraud":
                st.error(f"🚨 **FRAUD/SCAM DETECTED**\n\n{reason}")
                st.warning("This message appears to be a scam or phishing attempt.")
            else:
                st.success(f"✅ **SAFE MESSAGE**\n\n{reason}")
                st.info("This message appears to be safe and appropriate.")
    else:
        st.warning("Please enter some text to analyze.")

