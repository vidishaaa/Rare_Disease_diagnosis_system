"""
Demonstration script for the Rare Disease Diagnosis Support System
Shows the system capabilities with example cases.
"""

from symptom_matcher import SymptomMatcher
import pandas as pd

def demonstrate_system():
    """Demonstrate the system with various example cases."""
    print("🏥 Rare Disease Diagnosis Support System - Demonstration")
    print("=" * 60)
    
    # Initialize the system
    print("Loading system...")
    matcher = SymptomMatcher("disease_hpo_mappings.csv")
    matcher.load_mappings()
    print("✅ System loaded successfully!")
    
    # Example cases
    test_cases = [
        {
            "name": "Case 1: Neurological Symptoms",
            "symptoms": "intellectual disability, seizures, spasticity, macrocephaly",
            "description": "Patient with multiple neurological symptoms"
        },
        {
            "name": "Case 2: Muscular Symptoms", 
            "symptoms": "muscle weakness, hypotonia, delayed motor development",
            "description": "Patient with muscular and developmental issues"
        },
        {
            "name": "Case 3: Cardiac and Skeletal",
            "symptoms": "heart defect, short stature, facial dysmorphism",
            "description": "Patient with cardiac and skeletal abnormalities"
        },
        {
            "name": "Case 4: Vision and Hearing",
            "symptoms": "blindness, deafness, intellectual disability",
            "description": "Patient with sensory and cognitive impairments"
        }
    ]
    
    for i, case in enumerate(test_cases, 1):
        print(f"\n{'=' * 60}")
        print(f"🔍 {case['name']}")
        print(f"Description: {case['description']}")
        print(f"Symptoms: {case['symptoms']}")
        print("-" * 60)
        
        # Analyze symptoms
        candidates = matcher.analyze_symptoms(case['symptoms'], top_k=5)
        
        if candidates:
            print(f"Found {len(candidates)} potential matches:")
            for j, candidate in enumerate(candidates, 1):
                print(f"\n{j}. {candidate['disease_name']}")
                print(f"   Orpha Code: {candidate['orpha_code']}")
                print(f"   Confidence: {candidate['confidence_score']:.3f}")
                print(f"   Overlap: {candidate['overlap_score']:.3f}")
                print(f"   Matched: {candidate['match_count']}/{candidate['total_hpo_terms']} HPO terms")
                print(f"   Key matches: {', '.join(candidate['matched_symptoms'][:3])}")
        else:
            print("❌ No matches found")
        
        print("\n" + "=" * 60)

def show_system_statistics():
    """Display system statistics and capabilities."""
    print("\n📊 System Statistics")
    print("=" * 40)
    
    # Load data for statistics
    df = pd.read_csv("disease_hpo_mappings.csv")
    
    print(f"Total diseases in database: {df['orpha_code'].nunique():,}")
    print(f"Total HPO terms: {df['hpo_id'].nunique():,}")
    print(f"Total disease-HPO mappings: {len(df):,}")
    print(f"Average HPO terms per disease: {len(df) / df['orpha_code'].nunique():.1f}")
    
    # Show frequency distribution
    print(f"\nHPO Term Frequencies:")
    freq_counts = df['frequency'].value_counts()
    for freq, count in freq_counts.head(5).items():
        print(f"  {freq}: {count:,} terms")
    
    # Show sample diseases
    print(f"\nSample Diseases:")
    sample_diseases = df.groupby('orpha_code')['disease_name'].first().head(10)
    for orpha, name in sample_diseases.items():
        print(f"  • {name} (Orpha: {orpha})")

def main():
    """Main demonstration function."""
    try:
        # Show system statistics
        show_system_statistics()
        
        # Run demonstration cases
        demonstrate_system()
        
        print(f"\n🎉 Demonstration complete!")
        print(f"\nTo use the interactive web interface:")
        print(f"  streamlit run app.py")
        print(f"\nTo run the command-line interface:")
        print(f"  python symptom_matcher.py")
        
    except Exception as e:
        print(f"❌ Error during demonstration: {e}")
        print("Please ensure all data files are present and the system is properly set up.")

if __name__ == "__main__":
    main()

