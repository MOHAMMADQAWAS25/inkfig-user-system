# INKFIG-PROFILE-TOTALS-055

Codex integrates inkfig-user-system and inkfig-user-FE for the owner. No Flutter changes.

The user API returns visible Posts, Saved and Likes totals to the owner on the existing profile request. No migration required.

GET /profiles/{user_id} includes section_counts with posts, saved and likes only when the authenticated viewer owns the profile. The owner response uses private, no-store.

Count visible works in the existing profile query to avoid loading all three galleries or counting just the first page.

Section likes count the viewer's liked artworks. The header like_count still measures likes received. Exclude unpublished works and inactive artists.

The owner's private profile tabs display all totals on entry. Other profiles keep the existing public layout.

On profile entry load just the selected gallery. Successful likes, saves and deletions adjust private counts without opening the affected tabs.

Verify private counts on owner and visitor views, zero counts and pagination. Release user API then web. Revert web then user API if needed.
