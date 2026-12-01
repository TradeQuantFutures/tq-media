# Alexa Laurent — Master Asset Library

Source of truth for Alexa's appearance. Every agent reads this before generating or publishing anything featuring Alexa.

## Rules
- Owner-approved assets in `approved/` are the reference for every new generation. Always pass approved master portraits as character references when the tool supports it.
- Never change her face, hair or signature features, and never substitute a different model.
- New generations go to `pending/` with a sidecar `<file>.json`: prompt, model, settings, reference images used, credits, date, campaign.
- The owner approves → move to `approved/<category>/` and fill in `why_approved`. The owner rejects → move to `rejected/` and fill in `why_rejected`. Agents read both lists before generating.
- Commercial usage: record the tool and plan used (commercial rights required) in each sidecar.

## Character spec (v1, pending owner approval of the master portraits)
- A young adult woman; champagne blonde hair; soft natural layers; delicate light bangs; expressive, intelligent eyes; natural makeup; refined, effortless European wardrobe (silk, knitwear, tailored trousers, vintage denim); occasional reading glasses.
- Vibe: European cool girl, quiet luxury, intellectual curiosity, warmth. Not glamour-model perfect, not corporate stock.
- Settings: Parisian cafés, Italian terraces, European apartments, boutique hotels, NYC interiors, libraries, galleries, bookstores, home offices, trading workstations, tea rituals.
- Photography: natural light, candid poses, 35–50mm feel, subtle film grain, believable skin texture.

## Approved log
(none yet)

## Rejected log
(none yet)
