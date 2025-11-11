"""
Simple demonstration of the Rare Disease Diagnosis Support System
"""

from symptom_matcher import SymptomMatcher
import pandas as pd

def main():
    print("Rare Disease Diagnosis Support System - What This Project Does")
    print("=" * 70)
    
    print("\n1. PURPOSE:")
    print("   This system helps identify potential rare diseases based on patient symptoms.")
    print("   It uses a database of 4,314 rare diseases with their associated symptoms (HPO terms).")
    
    print("\n2. HOW IT WORKS:")
    print("   Step 1: You enter patient symptoms (e.g., 'intellectual disability, seizures')")
    print("   Step 2: System matches symptoms with disease database")
    print("   Step 3: System ranks diseases by similarity score")
    print("   Step 4: Shows top 5 most likely diseases with confidence scores")
    
    print("\n3. DATABASE:")
    print("   - Source: Orphadata (official rare disease database)")
    print("   - Diseases: 4,314 rare diseases")
    print("   - Symptoms: 8,702 different symptom terms")
    print("   - Mappings: 115,627 disease-symptom relationships")
    
    # Load the system
    print("\n4. LOADING SYSTEM...")
    matcher = SymptomMatcher("disease_hpo_mappings.csv")
    matcher.load_mappings()
    print("   System loaded successfully!")
    
    # Example 1
    print("\n5. EXAMPLE 1 - Neurological Symptoms:")
    symptoms1 = "intellectual disability, seizures, spasticity"
    print(f"   Input: '{symptoms1}'")
    
    candidates1 = matcher.analyze_symptoms(symptoms1, top_k=3)
    if candidates1:
        print("   Results:")
        for i, candidate in enumerate(candidates1, 1):
            print(f"   {i}. {candidate['disease_name']}")
            print(f"      Confidence: {candidate['confidence_score']:.3f}")
            print(f"      Matched symptoms: {candidate['match_count']} out of {candidate['total_hpo_terms']}")
    
    # Example 2
    print("\n6. EXAMPLE 2 - Muscular Symptoms:")
    symptoms2 = "muscle weakness, hypotonia"
    print(f"   Input: '{symptoms2}'")
    
    candidates2 = matcher.analyze_symptoms(symptoms2, top_k=3)
    if candidates2:
        print("   Results:")
        for i, candidate in enumerate(candidates2, 1):
            print(f"   {i}. {candidate['disease_name']}")
            print(f"      Confidence: {candidate['confidence_score']:.3f}")
            print(f"      Matched symptoms: {candidate['match_count']} out of {candidate['total_hpo_terms']}")
    
    print("\n7. USAGE OPTIONS:")
    print("   - Web Interface: streamlit run app.py")
    print("   - Command Line: python symptom_matcher.py")
    print("   - This Demo: python simple_demo.py")
    
    print("\n8. IMPORTANT NOTES:")
    print("   - This is for RESEARCH and EDUCATION only")
    print("   - NOT for actual medical diagnosis")
    print("   - Always consult healthcare professionals")
    
    print("\n" + "=" * 70)
    print("The system is ready to help identify potential rare diseases!")

if __name__ == "__main__":
    main()

