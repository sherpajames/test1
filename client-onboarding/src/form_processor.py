"""
Intake Form Processor

Processes client intake form data and validates responses.
"""

import json
from typing import Dict, List, Optional, Any
from pathlib import Path
from datetime import datetime


class FormProcessor:
    """
    Processes and validates client intake form data.
    """

    def __init__(self):
        """Initialize the form processor"""
        self.form_schema = self._load_form_schema()

    def _load_form_schema(self) -> Dict:
        """Load the intake form schema"""

        # Define the intake form structure
        schema = {
            "business_basics": [
                {"field": "business_name", "type": "text", "required": True},
                {"field": "website_url", "type": "url", "required": True},
                {"field": "industry", "type": "select", "required": True,
                 "options": ["hvac", "plumbing", "electrical", "medspa"]},
                {"field": "locations_served", "type": "text", "required": False}
            ],
            "brand_info": [
                {"field": "logo_upload", "type": "file", "required": False, "accept": ".png,.jpg,.svg"},
                {"field": "brand_colors", "type": "text", "required": False},
                {"field": "brand_voice", "type": "select", "required": False,
                 "options": ["professional", "friendly", "technical", "casual"]}
            ],
            "services": [
                {"field": "primary_services", "type": "textarea", "required": False},
                {"field": "service_area_radius", "type": "number", "required": False}
            ],
            "marketing": [
                {"field": "current_marketing", "type": "checkbox", "required": False,
                 "options": ["social media", "google ads", "email", "none"]},
                {"field": "marketing_goals", "type": "textarea", "required": False},
                {"field": "competitor_urls", "type": "textarea", "required": False}
            ],
            "preferences": [
                {"field": "video_frequency", "type": "select", "required": False,
                 "options": ["3/week", "5/week", "daily"]},
                {"field": "approval_preference", "type": "select", "required": False,
                 "options": ["approve all", "auto-publish low-risk", "monthly review"]}
            ]
        }

        return schema

    def process_form(self, form_data: Dict) -> Dict:
        """
        Process intake form responses.

        Args:
            form_data: Raw form data

        Returns:
            Processed and validated form data
        """
        print("Processing intake form...")

        processed = {
            'raw_data': form_data,
            'processed_data': {},
            'validation': {}
        }

        # Validate and process each field
        processed['validation'] = self.validate_form(form_data)

        if not processed['validation']['valid']:
            print(f"  ⚠️  Form has {len(processed['validation']['errors'])} errors")
            return processed

        # Process and normalize data
        processed['processed_data'] = self._normalize_form_data(form_data)

        print("✓ Form processed successfully")

        return processed

    def validate_form(self, form_data: Dict) -> Dict:
        """
        Validate form data against schema.

        Args:
            form_data: Form data to validate

        Returns:
            Validation result
        """
        errors = []
        warnings = []

        # Check required fields
        required_fields = self._get_required_fields()

        for field in required_fields:
            if field not in form_data or not form_data[field]:
                errors.append(f"Required field missing: {field}")

        # Validate field types
        for field_name, value in form_data.items():
            field_schema = self._get_field_schema(field_name)

            if field_schema:
                field_type = field_schema.get('type')

                # Validate URL
                if field_type == 'url' and value:
                    if not self._is_valid_url(value):
                        errors.append(f"Invalid URL: {field_name}")

                # Validate select options
                if field_type == 'select' and value:
                    options = field_schema.get('options', [])
                    if value not in options:
                        warnings.append(f"Unexpected value for {field_name}: {value}")

                # Validate number
                if field_type == 'number' and value:
                    try:
                        float(value)
                    except (ValueError, TypeError):
                        errors.append(f"Invalid number for {field_name}")

        # Check completeness
        completeness = self._calculate_completeness(form_data)

        if completeness < 50:
            warnings.append(f"Form is only {completeness}% complete")

        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings,
            'completeness': completeness
        }

    def _get_required_fields(self) -> List[str]:
        """Get list of required fields from schema"""

        required = []

        for section_fields in self.form_schema.values():
            for field_def in section_fields:
                if field_def.get('required', False):
                    required.append(field_def['field'])

        return required

    def _get_field_schema(self, field_name: str) -> Optional[Dict]:
        """Get schema definition for a field"""

        for section_fields in self.form_schema.values():
            for field_def in section_fields:
                if field_def['field'] == field_name:
                    return field_def

        return None

    def _is_valid_url(self, url: str) -> bool:
        """Check if URL is valid"""

        import re

        url_pattern = re.compile(
            r'^https?://'  # http:// or https://
            r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
            r'localhost|'  # localhost...
            r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
            r'(?::\d+)?'  # optional port
            r'(?:/?|[/?]\S+)$', re.IGNORECASE)

        # Also accept URLs without protocol
        if not url.startswith('http'):
            url = 'https://' + url
            return bool(url_pattern.match(url))

        return bool(url_pattern.match(url))

    def _calculate_completeness(self, form_data: Dict) -> int:
        """Calculate form completeness percentage"""

        total_fields = sum(len(fields) for fields in self.form_schema.values())
        filled_fields = sum(1 for value in form_data.values() if value)

        if total_fields == 0:
            return 0

        return int((filled_fields / total_fields) * 100)

    def _normalize_form_data(self, form_data: Dict) -> Dict:
        """Normalize and clean form data"""

        normalized = {}

        for field_name, value in form_data.items():
            # Skip empty values
            if value is None or value == '':
                continue

            field_schema = self._get_field_schema(field_name)

            if not field_schema:
                normalized[field_name] = value
                continue

            field_type = field_schema['type']

            # Normalize URLs
            if field_type == 'url':
                if not value.startswith('http'):
                    value = 'https://' + value
                normalized[field_name] = value

            # Parse comma-separated lists
            elif field_type == 'textarea' and field_name in ['primary_services', 'competitor_urls']:
                # Split by commas or newlines
                items = [item.strip() for item in value.replace('\n', ',').split(',')]
                normalized[field_name] = [item for item in items if item]

            # Parse checkbox values
            elif field_type == 'checkbox':
                if isinstance(value, str):
                    normalized[field_name] = [item.strip() for item in value.split(',')]
                else:
                    normalized[field_name] = value

            # Convert numbers
            elif field_type == 'number':
                try:
                    normalized[field_name] = float(value)
                except (ValueError, TypeError):
                    normalized[field_name] = value

            else:
                normalized[field_name] = value

        return normalized

    def save_form_template(self, output_path: str):
        """Save form schema as JSON template"""

        with open(output_path, 'w') as f:
            json.dump(self.form_schema, f, indent=2)

        print(f"Form template saved to {output_path}")


def main():
    """Example usage"""

    # Sample form data
    sample_form = {
        "business_name": "ABC Heating & Cooling",
        "website_url": "abchvac.com",
        "industry": "hvac",
        "locations_served": "Raleigh, Durham, Chapel Hill",
        "brand_colors": "#FF6B35, #004E89",
        "primary_services": "AC repair, heating installation, HVAC maintenance, duct cleaning",
        "video_frequency": "3/week",
        "approval_preference": "approve all"
    }

    processor = FormProcessor()

    print("Processing sample form...\n")

    result = processor.process_form(sample_form)

    print("\nValidation Results:")
    validation = result['validation']
    print(f"  Valid: {validation['valid']}")
    print(f"  Completeness: {validation['completeness']}%")

    if validation['errors']:
        print(f"  Errors: {validation['errors']}")

    if validation['warnings']:
        print(f"  Warnings: {validation['warnings']}")

    print("\nProcessed Data:")
    for key, value in result['processed_data'].items():
        if isinstance(value, list):
            print(f"  {key}: {len(value)} items")
        else:
            print(f"  {key}: {str(value)[:50]}")

    # Save template
    template_path = Path(__file__).parent.parent / "templates" / "intake_form.json"
    template_path.parent.mkdir(parents=True, exist_ok=True)
    processor.save_form_template(str(template_path))


if __name__ == "__main__":
    main()
