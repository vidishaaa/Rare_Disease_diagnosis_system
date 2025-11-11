"""
Streamlit UI for Rare Disease Diagnosis Support System
Provides a user-friendly interface for symptom analysis and disease matching.
"""

import streamlit as st
import pandas as pd
from symptom_matcher import SymptomMatcher
import time
import os

# Page configuration
st.set_page_config(
    page_title="Rare Disease Diagnosis Support",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 2rem;
    }
    .result-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 1rem 0;
    }
    .confidence-high {
        color: #28a745;
        font-weight: bold;
    }
    .confidence-medium {
        color: #ffc107;
        font-weight: bold;
    }
    .confidence-low {
        color: #dc3545;
        font-weight: bold;
    }
    .symptom-tag {
        background-color: #e3f2fd;
        color: #1976d2;
        padding: 0.2rem 0.5rem;
        border-radius: 0.25rem;
        font-size: 0.8rem;
        margin: 0.1rem;
        display: inline-block;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_symptom_matcher():
    """Load and cache the symptom matcher to avoid reloading on every interaction."""
    if not os.path.exists("disease_hpo_mappings.csv"):
        st.error("Disease-HPO mappings file not found. Please run the preprocessor first.")
        return None
    
    matcher = SymptomMatcher("disease_hpo_mappings.csv")
    matcher.load_mappings()
    return matcher

def get_confidence_class(score):
    """Get CSS class for confidence score styling."""
    if score >= 0.7:
        return "confidence-high"
    elif score >= 0.4:
        return "confidence-medium"
    else:
        return "confidence-low"

def display_candidate_disease(candidate, rank):
    """Display a candidate disease in a formatted card."""
    confidence_class = get_confidence_class(candidate['confidence_score'])
    
    st.markdown(f"""
    <div class="result-card">
        <h3>{rank}. {candidate['disease_name']}</h3>
        <p><strong>Orpha Code:</strong> {candidate['orpha_code']}</p>
        <p><strong>Confidence Score:</strong> <span class="{confidence_class}">{candidate['confidence_score']:.3f}</span></p>
        <p><strong>Overlap Score:</strong> {candidate['overlap_score']:.3f}</p>
        <p><strong>Matched Symptoms:</strong> {candidate['match_count']}/{candidate['total_hpo_terms']} HPO terms</p>
        <p><strong>Matched HPO Terms:</strong></p>
        <div>
    """, unsafe_allow_html=True)
    
    # Display matched symptoms as tags
    for symptom in candidate['matched_symptoms'][:10]:  # Show first 10
        st.markdown(f'<span class="symptom-tag">{symptom}</span>', unsafe_allow_html=True)
    
    if len(candidate['matched_symptoms']) > 10:
        st.markdown(f'<span class="symptom-tag">... and {len(candidate["matched_symptoms"]) - 10} more</span>', unsafe_allow_html=True)
    
    st.markdown("</div></div>", unsafe_allow_html=True)

def main():
    """Main application function."""
    # Header
    st.markdown('<h1 class="main-header">🏥 Rare Disease Diagnosis Support System</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Enter patient symptoms to find potential rare disease matches</p>', unsafe_allow_html=True)
    
    # Sidebar with information
    with st.sidebar:
        st.header("ℹ️ About This System")
        st.markdown("""
        This system helps identify potential rare diseases based on patient symptoms using the Orphadata database.
        
        **How it works:**
        1. Enter patient symptoms (comma-separated)
        2. System matches symptoms with HPO terms
        3. Ranks diseases by overlap score
        4. Shows top 5 candidate diseases
        
        **Data Source:** Orphadata en_product4.xml
        **Matching:** HPO (Human Phenotype Ontology) terms
        """)
        
        st.header("📊 System Status")
        if os.path.exists("disease_hpo_mappings.csv"):
            st.success("✅ Data loaded successfully")
            # Show some statistics
            df = pd.read_csv("disease_hpo_mappings.csv")
            st.metric("Total Diseases", df['orpha_code'].nunique())
            st.metric("Total HPO Terms", df['hpo_id'].nunique())
        else:
            st.error("❌ Data not found")
            st.info("Please run the preprocessor first to generate the mappings file.")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("🔍 Symptom Analysis")
        
        # Input area
        symptom_input = st.text_area(
            "Enter patient symptoms:",
            placeholder="Enter symptoms separated by commas or new lines. For example:\nintellectual disability, seizures, spasticity, macrocephaly",
            height=150,
            help="You can enter symptoms in any format - the system will automatically parse and normalize them."
        )
        
        # Analysis options
        col_a, col_b = st.columns(2)
        with col_a:
            top_k = st.slider("Number of results to show:", 1, 10, 5)
        with col_b:
            if st.button("🔍 Analyze Symptoms", type="primary", use_container_width=True):
                if not symptom_input.strip():
                    st.warning("Please enter some symptoms to analyze.")
                else:
                    # Load matcher
                    with st.spinner("Loading symptom matcher..."):
                        matcher = load_symptom_matcher()
                    
                    if matcher is None:
                        st.error("Failed to load symptom matcher. Please check the data files.")
                    else:
                        # Analyze symptoms
                        with st.spinner("Analyzing symptoms..."):
                            candidates = matcher.analyze_symptoms(symptom_input, top_k)
                        
                        if candidates:
                            st.success(f"Found {len(candidates)} potential matches!")
                            
                            # Display results
                            st.header("📋 Analysis Results")
                            for i, candidate in enumerate(candidates, 1):
                                display_candidate_disease(candidate, i)
                        else:
                            st.warning("No matching diseases found. Try different symptoms or check spelling.")
    
    with col2:
        st.header("📈 Quick Stats")
        
        if os.path.exists("disease_hpo_mappings.csv"):
            df = pd.read_csv("disease_hpo_mappings.csv")
            
            # Show frequency distribution
            freq_counts = df['frequency'].value_counts()
            st.subheader("HPO Term Frequencies")
            for freq, count in freq_counts.head(5).items():
                st.metric(freq, count)
            
            # Show sample diseases
            st.subheader("Sample Diseases")
            sample_diseases = df.groupby('orpha_code')['disease_name'].first().head(5)
            for orpha, name in sample_diseases.items():
                st.text(f"• {name} (Orpha: {orpha})")
        else:
            st.info("Run the preprocessor to see statistics")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; font-size: 0.9rem;">
        <p>⚠️ <strong>Disclaimer:</strong> This system is for research and educational purposes only. 
        It should not be used as a substitute for professional medical diagnosis or treatment.</p>
        <p>Data source: <a href="https://www.orphadata.com/" target="_blank">Orphadata</a></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()

