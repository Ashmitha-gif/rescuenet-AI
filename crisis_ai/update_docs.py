import glob
old_doc = '''"""
This system demonstrates event-driven multi-agent AI interaction, dynamic negotiation, and explainable decision-making in crisis environments.
"""'''
new_doc = '''"""
This system demonstrates event-driven multi-agent AI interaction, dynamic negotiation, and explainable decision-making in crisis environments.
"""'''
for f in glob.glob('*.py'):
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    content = content.replace(old_doc, new_doc)
    with open(f, 'w', encoding='utf-8') as file:
        file.write(content)
