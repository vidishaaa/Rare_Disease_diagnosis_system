"""
XML Preprocessor for Orphadata en_product4.xml
Extracts disease-HPO mappings and converts to CSV format for easier processing.
"""

import xml.etree.ElementTree as ET
import pandas as pd
import re
from typing import List, Dict, Tuple

class OrphadataPreprocessor:
    """
    Preprocesses Orphadata XML file to extract disease-HPO mappings.
    """
    
    def __init__(self, xml_file_path: str):
        """
        Initialize the preprocessor with XML file path.
        
        Args:
            xml_file_path (str): Path to the Orphadata XML file
        """
        self.xml_file_path = xml_file_path
        self.tree = None
        self.root = None
        
    def load_xml(self) -> None:
        """Load and parse the XML file."""
        print("Loading XML file...")
        self.tree = ET.parse(self.xml_file_path)
        self.root = self.tree.getroot()
        print(f"XML file loaded successfully. Root tag: {self.root.tag}")
        
    def extract_disease_hpo_mappings(self) -> List[Dict]:
        """
        Extract disease-HPO mappings from the XML structure.
        
        Returns:
            List[Dict]: List of dictionaries containing disease-HPO mappings
        """
        if self.root is None:
            raise ValueError("XML not loaded. Call load_xml() first.")
            
        print("Extracting disease-HPO mappings...")
        mappings = []
        
        # Find HPODisorderSetStatusList
        hpo_list = self.root.find('HPODisorderSetStatusList')
        if hpo_list is None:
            raise ValueError("HPODisorderSetStatusList not found in XML")
            
        total_entries = int(hpo_list.get('count', 0))
        print(f"Processing {total_entries} HPO disorder entries...")
        
        processed = 0
        for hpo_status in hpo_list:
            try:
                # Extract disorder information
                disorder = hpo_status.find('Disorder')
                if disorder is None:
                    continue
                    
                orpha_code_elem = disorder.find('OrphaCode')
                name_elem = disorder.find('Name')
                
                if orpha_code_elem is None or name_elem is None:
                    continue
                    
                orpha_code = orpha_code_elem.text
                disease_name = name_elem.text
                
                if not orpha_code or not disease_name:
                    continue
                
                # Extract HPO associations
                hpo_associations = disorder.find('HPODisorderAssociationList')
                if hpo_associations is None:
                    continue
                    
                for association in hpo_associations:
                    hpo = association.find('HPO')
                    if hpo is None:
                        continue
                        
                    hpo_id_elem = hpo.find('HPOId')
                    hpo_term_elem = hpo.find('HPOTerm')
                    
                    if hpo_id_elem is None or hpo_term_elem is None:
                        continue
                        
                    hpo_id = hpo_id_elem.text
                    hpo_label = hpo_term_elem.text
                    
                    if not hpo_id or not hpo_label:
                        continue
                    
                    # Extract frequency information
                    frequency_elem = association.find('HPOFrequency')
                    frequency = "Unknown"
                    if frequency_elem is not None:
                        freq_name = frequency_elem.find('Name')
                        if freq_name is not None and freq_name.text:
                            frequency = freq_name.text
                    
                    # Create mapping entry
                    mapping = {
                        'orpha_code': orpha_code,
                        'disease_name': disease_name,
                        'hpo_id': hpo_id,
                        'hpo_label': hpo_label,
                        'frequency': frequency
                    }
                    mappings.append(mapping)
                    
            except Exception as e:
                print(f"Error processing entry {processed}: {e}")
                continue
                
            processed += 1
            if processed % 500 == 0:
                print(f"Processed {processed}/{total_entries} entries...")
        
        print(f"Extraction complete. Found {len(mappings)} disease-HPO mappings.")
        return mappings
    
    def save_to_csv(self, mappings: List[Dict], output_file: str) -> None:
        """
        Save mappings to CSV file.
        
        Args:
            mappings (List[Dict]): List of disease-HPO mappings
            output_file (str): Output CSV file path
        """
        print(f"Saving mappings to {output_file}...")
        df = pd.DataFrame(mappings)
        df.to_csv(output_file, index=False)
        print(f"Saved {len(mappings)} mappings to {output_file}")
        
        # Print summary statistics
        print(f"\nSummary:")
        print(f"Unique diseases: {df['orpha_code'].nunique()}")
        print(f"Unique HPO terms: {df['hpo_id'].nunique()}")
        print(f"Average HPO terms per disease: {len(df) / df['orpha_code'].nunique():.2f}")
        
    def preprocess(self, output_file: str = "disease_hpo_mappings.csv") -> str:
        """
        Complete preprocessing pipeline.
        
        Args:
            output_file (str): Output CSV file path
            
        Returns:
            str: Path to the created CSV file
        """
        self.load_xml()
        mappings = self.extract_disease_hpo_mappings()
        self.save_to_csv(mappings, output_file)
        return output_file

def main():
    """Main function to run the preprocessor."""
    preprocessor = OrphadataPreprocessor("en_product4.xml")
    output_file = preprocessor.preprocess()
    print(f"\nPreprocessing complete! Output saved to: {output_file}")

if __name__ == "__main__":
    main()
