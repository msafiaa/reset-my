RESET MY Power BI starter pack
1. Save a backup of the blank PBIX. Open reset_model.tmdl in VS Code; confirm Windows path C:\Users\user\Desktop\RESET MY\reset-my\analytics\outputs exists; replace that root throughout if different. Copy all into a new TMDL View tab, Preview then Apply. Refresh from Home; approve local file access if prompted. Do not proceed if errors.
2. Open reset_measures.tmdl; copy all into a NEW TMDL tab, Preview then Apply. Do not reapply model script after measures (it replaces tables).
3. Report view > View > Themes > Browse for themes > reset_theme.json. Save.
4. Use dashboard_layout.md for visuals. Do not auto-create relationships: independent tables intentionally protect against mixed-grain aggregation.
Scripts generated from supplied CSV schema, not executed inside Power BI Desktop. No PBIX or visual objects are created by these scripts.
