# Warning Comments

These markers indicate incomplete work that should be resolved before merging:

{% for v in issues -%}
- `{{ v.details.file }}:{{ v.details.line }}` — {{ v.details.message }}
{% endfor %}

Resolve or remove these markers before merging.
