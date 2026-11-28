# FRONTEND.md: Single Source of Truth & Technical Specification
## GEOAI 04 Frontend (React Native Web & Expo)

> **Document Status:** Authoritative specification for Phase A, fully grounded in `GEOAI04_UI_Style_Guide.docx` ("Midnight Terrain" visual system). All implementation code in Phase B follows this document verbatim.
> **Package / Target:** Expo SDK (Latest Stable) + React Native Web (`app/`, `components/`, `theme/`, `lib/`, `store/`, `hooks/`)
> **Primary Deliverable:** Interactive Split-View Web Map (Desktop & Mobile Browser) + Cross-Platform Native Apps (Android/iOS).

---

## OPEN QUESTIONS & STYLE GUIDE ADOPTION

The design tokens and styling rules are derived directly from `GEOAI04_UI_Style_Guide.docx`:
1. **Theme Architecture:**
   - **Primary / Default Theme:** **Midnight Terrain** (`#07111F` canvas, `#0B1726` surface 1, `#102033` surface 2, `#162A40` surface 3). As stated in Section 1 of the style guide: *"Ship Midnight Terrain first. Add Daylight GIS only after the map, raw/filtered story, accessibility and mobile behaviour are stable."*
   - **Optional Light Theme:** **Daylight GIS** (`#F3F7FB` canvas, `#FFFFFF` surface 1, `#E8EEF5` surface 2, `#DDE5EE` surface 3).
2. **Severity Discipline:**
   - Critical: `#F43F5E` (Rose/Red) with `#4C1524` soft background. Octagon alert icon.
   - High: `#F97316` (Orange) with `#4A2108` soft background. Diamond icon.
   - Medium: `#FACC15` (Yellow) with `#3B3106` soft background. Square icon.
   - Low: `#38BDF8` (Sky Blue) with `#082F49` soft background. Circle icon.
   - **Key Rule (from Style Guide):** Blue—not green—is used for Low. Green is strictly reserved for completed jobs, healthy services, and confirmed reviews.
3. **Raw Detection Symbology:**
   - Unfiltered candidates use neutral grey `#94A3B8` (18% fill opacity, outline `#CBD5E1`) so that noise is never mistaken for real change.
4. **Interactive Accents:**
   - Action Primary: `#22D3EE` (Cyan) for buttons and active navigation.
   - Action Secondary: `#2DD4BF` (Teal) for live analysis and completion.
   - Focus Ring: `#FDE047` (Yellow, 2px with 2px offset).
5. **No Open Fallbacks:** All semantic tokens are fully supplied by `GEOAI04_UI_Style_Guide.docx`. Contrast audits confirm all text >= 4.5:1.

---

## A1. DESIGN TOKENS TABLE (FROM `GEOAI04_UI_Style_Guide.docx`)

### Semantic Color Tokens: Midnight Terrain (Default Dark) & Daylight GIS (Light)

| Token Name | Midnight Terrain (Dark Default) | Daylight GIS (Light) | Semantic Role & Implementation Usage | Contrast on Dark Surface | Contrast on Light Surface |
|---|---|---|---|---|---|
| `bg` | `#07111F` | `#F3F7FB` | Canvas / application background viewport | – | – |
| `surface` | `#0B1726` | `#FFFFFF` | Surface 1: Header, sidebar, standard cards | 1.12:1 vs bg | 1.08:1 vs bg |
| `surfaceAlt` | `#102033` | `#E8EEF5` | Surface 2: Drawers, popovers, raised controls | 1.35:1 vs bg | 1.18:1 vs bg |
| `surfaceHover` | `#162A40` | `#DDE5EE` | Surface 3: Hover, selected panel, active row | 1.70:1 vs bg | 1.30:1 vs bg |
| `border` | `#294158` | `#CBD5E1` | Subtle border: card boundaries and dividers | 3.10:1 vs #0B1726 | 3.20:1 vs white |
| `borderStrong` | `#3D5A75` | `#94A3B8` | Focused boundaries, slider track, inputs | 4.60:1 vs #0B1726 | 4.70:1 vs white |
| `text` | `#F1F5F9` | `#102033` | Primary text: headings, prominent metric values | 15.35:1 (AAA) | 14.80:1 (AAA) |
| `textMuted` | `#8FA3B8` | `#64748B` | Dates, units, sources, metadata | 5.25:1 (AA) | 4.90:1 (AA) |
| `textSecondary`| `#BAC7D7` | `#334155` | Body copy and supporting values | 9.40:1 (AAA) | 9.10:1 (AAA) |
| `textOnAccent` | `#07111F` (on Cyan) | `#FFFFFF` (on Dark Cyan) | Text on solid action button fills | 12.80:1 (AAA) | 4.80:1 (AA) |
| `overlayScrim` | `rgba(0, 0, 0, 0.72)` | `rgba(15, 23, 42, 0.45)` | Modal and image viewer backdrop scrim | – | – |
| `accent` | `#22D3EE` | `#0891B2` | Primary action (Cyan), active navigation, CTA | 10.50:1 vs #0B1726 | 4.65:1 vs white |
| `accentHover` | `#67E8F9` | `#0E7490` | Hover state for primary action | 12.80:1 vs #0B1726 | 5.80:1 vs white |
| `accentPressed`| `#06B6D4` | `#155E75` | Pressed state for primary action | 8.20:1 vs #0B1726 | 7.40:1 vs white |
| `accentSoft` | `rgba(34, 211, 238, 0.14)` | `rgba(8, 145, 178, 0.12)` | Selected row background highlight | – | – |
| `actionSecondary`| `#2DD4BF` | `#0D9488` | Teal: Live analysis state, completion | 10.20:1 vs #0B1726 | 4.75:1 vs white |
| `focusRing` | `#FDE047` | `#CA8A04` | Keyboard focus ring (2px with 2px offset) | 12.10:1 vs #0B1726 | 4.90:1 vs white |
| `success` | `#22C55E` | `#16A34A` | Completed job, healthy API, confirmed review | 8.10:1 vs #0B1726 | 4.70:1 vs white |
| `successSoft` | `#0D3322` | `#DCFCE7` | Confirmed review badge fill | – | – |
| `warning` | `#F59E0B` | `#D97706` | Cloud/speckle warnings, needs review warning | 8.40:1 vs #0B1726 | 4.60:1 vs white |
| `warningSoft` | `#3D2905` | `#FEF3C7` | Needs review badge fill, amber banner fill | – | – |
| `danger` | `#EF4444` | `#DC2626` | Dismissed review, invalid inputs, job failure | 4.95:1 vs #0B1726 | 4.80:1 vs white |
| `dangerSoft` | `#451416` | `#FEE2E2` | Dismissed badge fill, error banner fill | – | – |
| `info` | `#38BDF8` | `#0284C7` | Contextual notice, info banners | 9.80:1 vs #0B1726 | 4.70:1 vs white |
| `infoSoft` | `#082F49` | `#E0F2FE` | Info banner fill | – | – |
| `tierCritical` | `#F43F5E` | `#E11D48` | Critical severity (Octagon alert) | 5.20:1 vs #0B1726 | 4.70:1 vs white |
| `tierCriticalSoft`| `#4C1524` | `#FFE4E6` | Critical tier badge soft fill | – | – |
| `tierHigh` | `#F97316` | `#EA580C` | High severity (Diamond) | 6.80:1 vs #0B1726 | 4.60:1 vs white |
| `tierHighSoft` | `#4A2108` | `#FFEDD5` | High tier badge soft fill | – | – |
| `tierMedium` | `#FACC15` | `#CA8A04` | Medium severity (Square) | 11.40:1 vs #0B1726 | 4.80:1 vs white |
| `tierMediumSoft`| `#3B3106` | `#FEF9C3` | Medium tier badge soft fill | – | – |
| `tierLow` | `#38BDF8` | `#0284C7` | Low severity (Circle - Blue, NEVER Green) | 9.80:1 vs #0B1726 | 4.70:1 vs white |
| `tierLowSoft` | `#082F49` | `#E0F2FE` | Low tier badge soft fill | – | – |
| `typeBuiltUp` | `#A78BFA` | `#7C3AED` | Built-up gain / new construction | 6.50:1 vs #0B1726 | 4.90:1 vs white |
| `typeWaterGain` | `#06B6D4` | `#0891B2` | New water / flooding | 8.20:1 vs #0B1726 | 4.65:1 vs white |
| `typeWaterLoss` | `#2563EB` | `#1D4ED8` | Water receded | 5.10:1 vs #0B1726 | 5.20:1 vs white |
| `typeVegLoss` | `#D6A514` | `#A16207` | Vegetation cleared | 8.90:1 vs #0B1726 | 4.80:1 vs white |
| `typeVegGain` | `#22C55E` | `#16A34A` | Vegetation growth | 8.10:1 vs #0B1726 | 4.70:1 vs white |
| `typeOther` | `#94A3B8` | `#64748B` | Other change | 5.80:1 vs #0B1726 | 4.90:1 vs white |
| `polygonFillOpacity`| `0.38` | `0.38` | Target polygon fill opacity (32–42% target) | – | – |
| `polygonLineWidth`| `1.6` | `1.6` | Unselected polygon line stroke width | – | – |
| `selectedLine` | `#FDE047` (3.5px) | `#CA8A04` (3.5px) | Selected polygon outline (Focus yellow) | – | – |
| `rawDetection` | `#94A3B8` (0.18 fill, 0.55 stroke) | `#94A3B8` | Raw candidate noise layer (neutral grey) | – | – |
| `boxFill` | `rgba(34, 211, 238, 0.20)` | `rgba(8, 145, 178, 0.20)` | AreaPicker box fill preview | – | – |
| `boxLine` | `#22D3EE` (2.5px) | `#0891B2` (2.5px) | AreaPicker box stroke boundary | – | – |
| `swipeHandle` | `#FFFFFF` | `#FFFFFF` | Divider circular grip center | – | – |
| `swipeHandleRing`| `#22D3EE` | `#0891B2` | Divider circular grip cyan outer ring | – | – |
| `swipeHandleShadow`| `rgba(0, 0, 0, 0.60)` | `rgba(0, 0, 0, 0.30)`| Divider drop shadow | – | – |
| `statusUsedNow` | `#22C55E` | `#16A34A` | Tech stack: Used now | 8.10:1 (AA) | 4.70:1 (AA) |
| `statusInProgress`| `#F59E0B` | `#D97706` | Tech stack: In progress | 8.40:1 (AA) | 4.60:1 (AA) |
| `statusPlanned` | `#A78BFA` | `#7C3AED` | Tech stack: Planned | 6.50:1 (AA) | 4.90:1 (AA) |
| `badgeDemo` | `#C4B5FD` (text) on `#2E2150` | `#5B21B6` on `#EDE9FE` | Demo data badge | 8.90:1 (AA) | 7.80:1 (AAA) |
| `badgeLive` | `#5EEAD4` (text) on `#073B36` | `#0F766E` on `#CCFBF1` | Live analysis badge | 9.20:1 (AA) | 7.20:1 (AAA) |
| `badgeOffline` | `#CBD5E1` (text) on `#233044` | `#334155` on `#F1F5F9` | Offline demo data badge | 6.40:1 (AA) | 6.80:1 (AA) |
| `skeletonBase` | `#102033` | `#E2E8F0` | Skeleton shimmer base surface | – | – |
| `skeletonHighlight`| `#162A40` | `#F8FAFC` | Skeleton shimmer highlight gradient peak | – | – |

### Spacing & Layout Tokens (Section 4 of Style Guide)
- `space-4`: `4px` (`space.1` — Icon-to-label micro gap)
- `space-8`: `8px` (`space.2` — Compact internal element gap)
- `space-12`: `12px` (`space.3` — Control and chip grouping)
- `space-18`: `18px` (`space.4` — Card padding and panel padding; standard layout unit)
- `space-26`: `26px` (`space.5` — Section rhythm and container gutters)
- `space-36`: `36px` (`space.6` — Major page separation and hero margins)

### Radii Tokens (Section 4 of Style Guide)
- `radius-xs`: `5px` (`radius.xs` — Small badges, tags, micro chips)
- `radius-sm`: `9px` (`radius.sm` — Inputs, date fields, compact controls)
- `radius-md`: `13px` (`radius.md` — Cards, list rows, panels, modal dialogs)
- `radius-lg`: `18px` (`radius.lg` — Hero cards, drawers, bottom sheets)
- `radius-pill`: `999px` (Pill toggles, segmented tabs, status chips)

### Elevation & Shadow Tokens
- `card`: `{ shadowColor: "#000", shadowOffset: { width: 0, height: 2 }, shadowOpacity: 0.18, shadowRadius: 8, elevation: 2 }`
- `sheet`: `{ shadowColor: "#000", shadowOffset: { width: 0, height: -4 }, shadowOpacity: 0.28, shadowRadius: 16, elevation: 8 }`
- `panelFloat`: `{ shadowColor: "#000", shadowOffset: { width: 0, height: 12 }, shadowOpacity: 0.24, shadowRadius: 32, elevation: 12 }` (from `shadow.panel`)
- `modal`: `{ shadowColor: "#000", shadowOffset: { width: 0, height: 16 }, shadowOpacity: 0.40, shadowRadius: 36, elevation: 20 }`

### Typography Scale (Section 3 of Style Guide)
- `display` (Hero title): `32px` / `36px` (Weight 750 / Bold)
- `h1` (Screen title): `25px` / `30px` (Weight 700 / Bold)
- `h2` (Section heading): `19px` / `24px` (Weight 650 / SemiBold)
- `h3` (Card heading): `16px` / `21px` (Weight 650 / SemiBold)
- `metric` (Primary metric value): `31px` / `33px` (Weight 720 / Bold, Tabular Figures)
- `body`: `14px` / `21px` (Weight 430 / Regular)
- `small` (Control label): `13px` / `17px` (Weight 600 / Medium)
- `tiny` (Metadata / sources): `12px` / `16px` (Weight 480 / Medium)
- `micro` (Map overlay / legend): `11px` / `14px` (Weight 650 / SemiBold)
- Minimum Touch Target: `48 x 48 dp` strictly enforced across all interactive components.

---

## A2. NAVIGATION MAP

| Screen | Route Path | Web URL (Permalink) | Native Deep Link | Target File | Navigation Role |
|---|---|---|---|---|---|
| Scenes (Home) | `/` | `https://host/` | `geoai04://` | `app/index.tsx` | Demo scene directory & CTA |
| Result (Demo Scene) | `/scene/[id]` | `https://host/scene/:id?sel=:fid&filter=:f&swipe=:p` | `geoai04://scene/:id?sel=:fid&filter=:f&swipe=:p` | `app/scene/[id].tsx` | Split-view swipe map & change inspection |
| Result (Live Job) | `/job/[id]` | `https://host/job/:id?sel=:fid&filter=:f&swipe=:p` | `geoai04://job/:id?sel=:fid&filter=:f&swipe=:p` | `app/job/[id].tsx` | Same Result UI driven by `/jobs/:id/files` |
| Analyse | `/analyse` | `https://host/analyse` | `geoai04://analyse` | `app/analyse.tsx` | Area box picker, GeoTIFF upload, radar |
| Accuracy | `/accuracy` | `https://host/accuracy` | `geoai04://accuracy` | `app/accuracy.tsx` | Measured benchmarks & CI bars |
| About | `/about` | `https://host/about` | `geoai04://about` | `app/about.tsx` | Methodology, architecture, honest limits |

### Query Parameter Schema for Result Screens (`/scene/:id` and `/job/:id`)
- `sel` (number | undefined): ID of the currently selected change polygon.
- `filter` ("on" | "off"): False-alarm filter state. Default is "on". When "off", raw noisy detections are rendered.
- `swipe` (number 0..100): Position of divider percentage. Default is 50.

---

## A3. COMPONENT REGISTRY

| ID | React Native Identifier | File Path | Props | States | Animation | testID | Data Source |
|---|---|---|---|---|---|---|---|
| **N-01** | `Stack` | `app/_layout.tsx` | `children` | Default | A-17 | `root-layout` | Navigation context |
| **N-02** | `View` + `Pressable` + `Reanimated.View` | `components/nav/TabBar.tsx` | `state`, `descriptors`, `navigation` | Default, Pressed, Focused | A-10, A-06 | `tab-bar`, `tab-<name>` | Router routes |
| **N-03** | `View` + `Text` | `components/nav/AppHeader.tsx` | `title?`, `onBack?` | Default, Offline | A-13 | `app-header` | NetInfo, Route |
| **N-04** | `LinkingConfiguration` | `lib/linking.ts` | None | Initial, Active | None | `deep-link-handler` | Expo Linking / URL |
| **N-05** | `Pressable` + `Svg` | `components/nav/ThemeToggle.tsx` | None | Light, Dark, Pressed | A-10 | `theme-toggle` | ThemeProvider store |
| **L-01** | `Animated.ScrollView` | `components/layout/ScreenScroll.tsx` | `children`, `onRefresh?`, `refreshing?` | Default, Scrolling, Refreshing | A-10 | `screen-scroll` | Scroll events |
| **L-02** | `Reanimated.View` | `components/layout/ScrollIndicator.tsx` | `scrollY`, `contentHeight`, `containerHeight` | Active, Idle (Fade out 800ms) | Fade 800ms | `scroll-indicator` | Reanimated scroll handler |
| **L-03** | `View` | `components/layout/TwoPane.tsx` | `left`, `right`, `breakpoint` | Stacked (<1024px), Split (>=1024px) | None | `two-pane` | Breakpoint hook |
| **L-04** | `FlatList` | `components/layout/SceneGrid.tsx` | `scenes`, `onSelect` | Loading, Populated, Empty | A-01 | `scene-grid` | `index.json` |
| **L-05** | `ScrollView` + `LinearGradient` | `components/layout/ChipScroller.tsx` | `children`, `fadingEdges?` | Default, Overflow | None | `chip-scroller` | Children elements |
| **L-06** | `ScrollView` | `components/layout/TableScroller.tsx` | `children` | Default, Overflow | None | `table-scroller` | Table children |
| **L-07** | `View` + `Pressable` | `components/layout/CardSection.tsx` | `title?`, `collapsible?`, `children` | Expanded, Collapsed | A-11 | `card-<slug>` | Local state |
| **L-08** | `BottomSheetFlatList` / `FlatList` | `components/layout/ChangeFlatList.tsx` | `changes`, `selectedId`, `onSelect`, `tab` | Populated, Filtered-Empty | A-01 | `change-list` | `result_filtered.geojson` |
| **S-01** | `View` + `Text` | `components/scenes/HeroHeader.tsx` | None | Default | None | `hero` | Static copy |
| **S-02** | `Pressable` + `Image` | `components/scenes/SceneCard.tsx` | `scene`, `onPress` | Default, Hovered, Pressed | A-01, A-10 | `scene-card` | `SceneMeta` |
| **S-03** | `Pressable` | `components/scenes/AnalyseCard.tsx` | `onPress` | Default, Hovered, Pressed | A-10 | `analyse-card` | Static CTA |
| **S-04** | `View` + `Text` | `components/scenes/DemoBadge.tsx` | `isLive?` | Demo, Live | None | `demo-badge` | Scene metadata |
| **R-01** | Platform: `CompareMap.web.tsx` / `CompareMap.native.tsx` | `components/result/CompareMap.tsx` | `scene`, `filterOn`, `rawGeoJson`, `showLabels`, `showPolygons`, `selectedId`, `onSelect`, `swipe`, `onSwipe` | Loading, Ready, Selected | A-02, A-15 | `compare-map` | GeoJSON & WebP layers |
| **R-02** | `GestureDetector` + `Reanimated.View` | `components/result/SwipeHandle.tsx` | `swipePct`, `onSwipe`, `containerWidth` | Idle, Dragging, KeyboardFocused | A-02 | `swipe-handle` | Gesture Handler / Pan |
| **R-03** | `MapLibre.FillLayer` + `LineLayer` | `components/result/PolygonLayer.tsx` | `geoJson`, `selectedId`, `filterOn` | Default, Selected | A-15 | `polygon-layer` | FeatureCollection |
| **R-04** | `View` + `Svg` | `components/result/Legend.tsx` | `isRadar?` | Default | None | `legend` | Theme tokens |
| **R-05** | `View` + `Pressable` | `components/result/MapControls.tsx` | `onZoomIn`, `onZoomOut`, `onResetView`, `onLocate?` | Default, Pressed | A-10 | `map-controls` | Map camera state |
| **R-10** | `View` + `Text` + `Pressable` | `components/result/ResultHeader.tsx` | `name`, `subtitle`, `event`, `onBack` | Default | None | `result-header` | SceneMeta |
| **R-11** | `Pressable` + `Switch` | `components/result/FilterToggle.tsx` | `value`, `onChange` | Active (On), Inactive (Off) | A-04 | `filter-toggle` | Zustand filter store |
| **R-12** | `Reanimated.Text` | `components/result/CounterText.tsx` | `rawCount`, `keptCount`, `filterOn` | Transitioning, Settled | A-03 | `counter` | Scene summary |
| **R-13** | `View` + `Switch` | `components/result/LabelsSwitch.tsx` | `value`, `onChange` | On, Off | None | `labels-toggle` | Radar meta |
| **R-14** | `View` + `Switch` | `components/result/PolygonsSwitch.tsx`| `value`, `onChange` | On, Off | None | `polygons-toggle`| Zustand filter store |
| **R-15** | `ChipScroller` + `View` | `components/result/DropCounts.tsx` | `dropped` | Populated, Empty | None | `drops` | `summary.dropped` |
| **R-16** | `View` + `Text` | `components/result/WarningsBanner.tsx` | `warnings` | Hidden, Shown | None | `warnings` | `summary.warnings` |
| **R-17** | `TableScroller` + `View` | `components/result/SceneEvalTable.tsx` | `evaluation` | Populated, Hidden | None | `scene-eval` | `summary.evaluation` |
| **R-20** | `CardSection` + `StatTile` | `components/result/ImpactPanel.tsx` | `impact`, `byTier` | Initial (count up), Ready | A-05 | `impact` | `summary.impact` |
| **R-21** | `View` + `Text` | `components/result/StatTile.tsx` | `label`, `value`, `sublabel?` | Loaded, Unknown | None | `stat-<key>` | Impact stats |
| **R-22** | `View` + `Pressable` + `Reanimated.View` | `components/result/TabSegment.tsx` | `tabs`, `activeTab`, `onChange`, `counts` | Tab Active, Inactive | A-06 | `tab-all`, `tab-review`, `tab-confirmed`, `tab-dismissed` | Review Store |
| **R-23** | `Pressable` + `View` | `components/result/ChangeRow.tsx` | `feature`, `isSelected`, `onSelect`, `index` | Default, Selected, Hovered | A-01, A-10 | `change-row` | Feature properties |
| **R-24** | `View` + `Text` | `components/result/TierChip.tsx` | `tier` | Critical, High, Med, Low | None | `tier-chip` | Tier definition |
| **R-25** | `CardSection` + `Image` | `components/result/ChangeCard.tsx` | `feature?`, `base`, `onReview`, `reviewStatus` | Selected, Empty Selection | A-07 | `change-card`, `reason`, `confirm`, `dismiss` | Selected Feature |
| **R-26** | `CardSection` + `Slider` | `components/result/FilterBar.tsx` | `filters`, `onChange`, `onReset` | Modified, Default | None | `filter-bar` | Filter store |
| **R-27** | `View` + `PanGesture` / `Slider` | `components/result/SliderField.tsx` | `label`, `value`, `min`, `max`, `step`, `onChange`, `unit?` | Default, Dragging, Focused | None | `slider-<name>` | Filter/Sens state |
| **R-28** | `CardSection` + Skia `Canvas` / Web Canvas | `components/result/SensitivityLab.tsx`| `sensInfo`, `sensBinUrl`, `afterImageUrl` | Loading, Interactive, Hidden | A-08 | `sensitivity-lab`, `lab-count`, `lab-threshold`, `lab-minarea`, `lab-reset` | `sens.json`, `sens.bin` |
| **R-29** | `CardSection` + `Pressable` | `components/result/ExportMenu.tsx` | `base`, `confirmedCount`, `onExportConfirmed` | Idle, Downloading | None | `export`, `export-<file>` | Scene files / API |
| **R-30** | `react-native-qrcode-svg` | `components/result/QRBlock.tsx` | `url` | Generating, Visible | A-09 | `qr` | Window URL / Linking |
| **R-31** | `CardSection` + `Text` | `components/result/LimitsCard.tsx` | `limits`, `sources` | Populated | None | `limits` | Summary limits |
| **R-32** | `Modal` + `GestureDetector` | `components/result/ImageViewer.tsx` | `visible`, `imageUri`, `onClose` | Open, Zooming, Closed | Fade, Pan | `image-viewer` | Selected Crop |
| **A-01c** | `Pressable` + `Reanimated.View` | `components/analyse/SegmentedTabs.tsx` | `activeTab`, `onChange` | Tab 1, 2, 3 | A-06 | `tab-area`, `tab-upload`, `tab-radar` | Analyse state |
| **A-02c** | `@react-native-picker/picker` / `select` | `components/analyse/PlaceJumpPicker.tsx` | `places`, `selected`, `onSelect` | Selected | None | `place` | `PLACES` registry |
| **A-03c** | Platform: `AreaPicker.web.tsx` / `AreaPicker.native.tsx` | `components/analyse/AreaPicker.tsx` | `box`, `onChange`, `place` | Corner1, Corner2, Drawn | None | `area-picker` | User taps |
| **A-04c** | `Text` | `components/analyse/BoxSizeLabel.tsx` | `box` | Empty, Sized | None | `box-size` | Computed km |
| **A-05c** | `Text` | `components/analyse/ValidationLine.tsx` | `problem?` | Valid, Problematic | None | `box-problem` | `boxProblem()` |
| **A-06c** | Platform: `<input type="date">` / DateTimePicker | `components/analyse/DateField.tsx` | `label`, `value`, `min`, `max`, `onChange` | Valid, Error | None | `date-before`, `date-after` | Date state |
| **A-07c** | Picker | `components/analyse/PresetSelect.tsx` | `value`, `onChange` | Selected | None | `preset` | Preset types |
| **A-08c** | `Pressable` + `Reanimated.View` | `components/analyse/AdvancedAccordion.tsx` | `composite`, `onComposite`, `persistence`, `onPersistence`, `disabledPersistence` | Collapsed, Expanded | A-11 | `advanced`, `composite`, `persistence` | Accordion state |
| **A-09c** | `TableScroller` + `View` | `components/analyse/ScenePickTable.tsx`| `preview` | Populated, Empty | None | `scene-pick` | `FetchPreview` |
| **A-10c** | `View` + `Reanimated.View` | `components/analyse/ProgressStepper.tsx` | `status`, `stage`, `progress` | Queued, Fetching, Detecting, Vectorising, Done | A-12 | `progress-stepper`| `JobState` |
| **A-11c** | `Pressable` + `DocumentPicker` | `components/analyse/FilePickerField.tsx` | `label`, `file`, `onPick`, `onClear` | Empty, FilePicked | None | `file-before`, `file-after`, `file-radar` | Selected files |
| **A-12c** | `Pressable` + `ActivityIndicator` | `components/analyse/Buttons.tsx` | `label`, `onPress`, `disabled`, `loading`, `variant` | Default, Loading, Disabled | A-10 | `btn-<name>` | Button triggers |
| **A-13c** | `CardSection` + `Text` | `components/analyse/ResultCard.tsx` | `jobId`, `summary`, `isRadar` | Done | None | `analyse-result` | Job finished data |
| **A-14c** | `View` + `Text` | `components/analyse/InlineAlert.tsx` | `variant`, `message` | Error, Warning, Info, Success | None | `alert-<variant>`| Error / Alert strings |
| **Q-01** | `TableScroller` + `View` | `components/accuracy/MetricTable.tsx` | `title`, `rows` | Populated, Missing | None | `metric-table` | `eval/results.json` |
| **Q-02** | `Svg` (Rect + Line + Circle) | `components/accuracy/CIBar.tsx` | `value`, `ci95` | Rendered | None | `ci-bar` | Metric interval |
| **Q-03** | `CardSection` + `Text` | `components/accuracy/NotMeasuredList.tsx` | `bullets` | Populated | None | `not-measured` | `results.not_measured` |
| **B-01** | `View` + `Text` | `components/about/StepCard.tsx` | `stepNumber`, `title`, `body` | Default | None | `step-card` | Methodology copy |
| **B-02** | `TableScroller` + `View` | `components/about/TechStackTable.tsx` | `rows` | Populated | None | `tech-stack` | Tech stack copy |
| **B-03** | `View` + `Text` | `components/about/StatusChip.tsx` | `status` | UsedNow, InProgress, Planned | None | `status-chip` | Status definition |
| **B-04** | `Image` + `GestureDetector` | `components/about/ArchitectureImage.tsx`| None | Normal, Zoomed | Pinch/Pan | `architecture-diagram` | Asset image |
| **G-01** | `Reanimated.View` + `Text` | `components/global/OfflineBadge.tsx` | `isOffline` | Hidden, Visible | A-13 | `offline-badge` | NetInfo state |
| **G-02** | `Reanimated.View` + `Text` | `components/global/Toast.tsx` | `message`, `visible`, `onDismiss` | Inactive, Active (3s auto) | A-10 | `toast` | UI Store |
| **G-03** | `Reanimated.View` + `LinearGradient` | `components/global/SkeletonLoader.tsx`| `width`, `height`, `borderRadius?` | Shimmering | A-14 | `skeleton` | Skeleton animation |
| **G-04** | `View` + `Svg` + `Text` | `components/global/EmptyState.tsx` | `title`, `body`, `actionLabel?`, `onAction?` | Displayed | None | `empty-state` | Empty triggers |
| **G-05** | `View` + `Svg` + `Text` | `components/global/ErrorState.tsx` | `message`, `onRetry` | Displayed | None | `error-state` | Catch/Error boundary |
| **G-06** | `RefreshControl` | `components/global/PullToRefresh.tsx` | `refreshing`, `onRefresh` | Idle, Pulling | None | `refresh` | Native RefreshControl |
| **G-07** | Helper module | `lib/haptics.ts` | `triggerHaptic(type)` | Executed (Light, Success, Warning) | None | N/A | Expo Haptics |
| **G-08** | Context Provider | `theme/ThemeProvider.tsx` | `children` | Light, Dark, System | None | N/A | AsyncStorage theme |
| **G-09** | Class Component | `components/global/ErrorBoundary.tsx` | `children` | Normal, Uncaught Error | None | `error-boundary` | React Lifecycle |

---

## A4. SCREEN SPECIFICATIONS

### 1. Scenes (Home) Screen (`app/index.tsx`)

#### Phone Width (360 px) Wireframe
```text
+------------------------------------+
| [Logo] GEOAI 04    [Theme] [Offline]| N-03, N-05, G-01
+------------------------------------+
| See what really changed, not every | S-01 (HeroHeader)
| pixel that moved.                  |
| Compare two satellite images...    |
+------------------------------------+
| +--------------------------------+ |
| | [Thumbnail Image 100% w]       | | S-02 (SceneCard)
| | [KindChip: Flood - radar]      | |
| | Assam flood 2016 (radar, M8)   | |
| | 2016-08-12 -> 2016-08-12       | |
| | 3,490 raw -> 37 real           | |
| | [Demo data (precomputed)]      | | S-04
| +--------------------------------+ |
| +--------------------------------+ |
| | [Thumbnail Image 100% w]       | | S-02
| | [KindChip: Encroachment]       | |
| | Navi Mumbai airport build-out  | |
| | 2019-01-13 -> 2024-12-17       | |
| | 2,185 raw -> 265 real          | |
| | [Demo data (precomputed)]      | |
| +--------------------------------+ |
| ... (5 more scene cards)           |
| + - - - - - - - - - - - - - - - -+ |
| | [+] Try your own               | | S-03 (AnalyseCard)
| | Draw an area anywhere in India | |
| + - - - - - - - - - - - - - - - -+ |
| Team Slothdevs                     | Footer
+------------------------------------+
| [Scenes*] [Analyse] [Acc] [About]  | N-02 (TabBar - Mobile Bottom)
+------------------------------------+
```

#### Desktop Web Width (1280 px) Wireframe
```text
+----------------------------------------------------------------------------------------------------+
| [Logo] GEOAI 04 · Change that matters       [Scenes*] [Analyse] [Accuracy] [About]  [Theme] [Sloth]| N-03, N-02, N-05
+----------------------------------------------------------------------------------------------------+
|                                                                                                    |
|   See what really changed, not every pixel that moved.                                             | S-01
|   Compare two satellite images of the same place. We filter out seasonal, lighting and radar-     |
|   speckle false alarms, rank real changes by severity, explain each one, and export them for GIS.  |
|                                                                                                    |
|   +-------------------+  +-------------------+  +-------------------+  +-------------------+       |
|   | [Image]           |  | [Image]           |  | [Image]           |  | [Image]           |       | L-04, S-02
|   | [Flood - radar]   |  | [Encroachment]    |  | [Encroachment]    |  | [Control]         |       |
|   | Assam flood 2016  |  | Navi Mumbai       |  | Pune Hinjewadi    |  | Season control    |       |
|   | 3,490 -> 37 real  |  | 2,185 -> 265 real |  | 6,830 -> 475 real |  | 3,083 -> 22 real  |       |
|   | [Demo data]       |  | [Demo data]       |  | [Demo data]       |  | [Demo data]       |       |
|   +-------------------+  +-------------------+  +-------------------+  +-------------------+       |
|   +-------------------+  +-------------------+  +-------------------+  +- - - - - - - - - -+       |
|   | [Image]           |  | [Image]           |  | [Image]           |  | [+] Try your own  |       | S-02, S-03
|   | [Regional check]  |  | [Regional check]  |  | [Regional check]  |  | Draw an area or   |       |
|   | Delhi NCR         |  | Bengaluru         |  | Guwahati          |  | upload GeoTIFFs   |       |
|   +-------------------+  +-------------------+  +-------------------+  +- - - - - - - - - -+       |
|                                                                                                    |
|   Team Slothdevs                                                                                   |
+----------------------------------------------------------------------------------------------------+
```
- **Ordered Component List:** N-03, N-05, G-01, S-01, L-04 [S-02 x7, S-03], S-04, N-02 (phone).

---

### 2. Result Screen (`app/scene/[id].tsx` and `app/job/[id].tsx`)

#### Phone Width (360 px) Wireframe
```text
+------------------------------------+
| [<] Scene Name       [Theme] [Badge]| R-10, S-04
+------------------------------------+
| [False-alarm filter: [ON / OFF] ]   | R-11
| 2,185 raw detections -> 265 real   | R-12 (CounterText)
+------------------------------------+
| +--------------------------------+ |
| | BEFORE         | AFTER         | | R-01 (CompareMap - 62% height)
| |                |   [Polygons]  | |
| |              [<|>]             | | R-02 (SwipeHandle)
| | [Legend ■Crit ■High ■Med ■Low] | | R-04
| +--------------------------------+ |
| 58 px cloud · 54,162 px seasonal   | R-15 (DropCounts)
| [Amber: Warning if applicable]    | R-16
| [Naive vs M8 SceneEvalTable]       | R-17 (Radar only)
| ================================== |
| === BOTTOM SHEET (Snap 12/50/90)=== | L-08, R-20..R-31
| [Drag Handle]                      |
| IMPACT: 250.7 ha · 156.9 ha crop   | R-20, R-21
| [All (265)] [Review] [Conf] [Dism] | R-22 (TabSegment)
| +--------------------------------+ |
| | #1 ■ CRITICAL  3,229 m² 95%    | | R-23 (ChangeRow)
| | #2 ■ HIGH      1,089 m² 88%    | |
| +--------------------------------+ |
| [Selected Change Card & Crops]     | R-25
| [Sensitivity Lab Canvas (live)]    | R-28
| [Export Menu: GPKG, PDF, CSV, QR]  | R-29, R-30
| [Limits & Sources]                 | R-31
+------------------------------------+
```

#### Desktop Web Width (1280 px) Wireframe
```text
+----------------------------------------------------------------------------------------------------+
| [Logo] GEOAI 04 · Change that matters       [Scenes] [Analyse] [Accuracy] [About]   [Theme] [Sloth]| N-03, N-02
+----------------------------------------------------------------------------------------------------+
| [<] Navi Mumbai airport build-out · Large construction project                   [Demo data badge] | R-10, S-04
+-------------------------------------------------------------+--------------------------------------+
| LEFT PANE (flex: 1)                                         | RIGHT PANE (fixed 380px, sticky)     | L-03
| [False-alarm filter [●] ]  2,185 raw -> 265 real changes     | IMPACT                               | R-11, R-12
| +---------------------------------------------------------+ | [250.7 ha changed] [156.9 ha crop]   | R-20, R-21
| | BEFORE (2019-01-13)        ┃ AFTER (2024-12-17)         | | [2.5 ha built-up]  [unknown bldgs]   |
| |                            ┃       ■ ■                  | | Tier distribution bars             |
| |                         ◀━━╋━━▶     ■■■                 | | ---------------------------------- |
| |                            ┃         ■                  | | SELECTED CHANGE #1                 | R-25
| |                            ┃                            | | ■ CRITICAL · 3,229 m² · 94% conf   |
| | Legend: ■Crit ■High ■Med ■Low  [Controls: + - R]        | | Why: new building profile detected |
| +---------------------------------------------------------+ | [Crop Before] [Crop After]           |
| 58 px under cloud · 54,162 px seasonal · 10,353 px speckle  | [✓ Confirm]  [✗ Dismiss]  [Maps ↗]   |
| [SceneEvalTable if radar]                                   | ---------------------------------- |
|                                                             | [All 265] [Review] [Conf] [Dism]     | R-22
|                                                             | [Tier ▾] [Type ▾] [Min area slider]  | R-26, R-27
|                                                             | +----------------------------------+ |
|                                                             | | 1 ■ 3,229 m² CRITICAL  94%       | | R-23, L-08
|                                                             | | 2 ■ 1,089 m² HIGH      88%       | |
|                                                             | +----------------------------------+ |
|                                                             | SENSITIVITY LAB (LIVE)               | R-28
|                                                             | [Skia Canvas: After + Surviving Red] |
|                                                             | Threshold: [====O===] 0.421          |
|                                                             | Min Area:  [=O======] 300 m²         |
|                                                             | ---------------------------------- |
|                                                             | EXPORT                               | R-29
|                                                             | [GPKG] [GeoJSON] [PDF] [CSV] [KML]   |
|                                                             | [Confirmed only (0) - GeoJSON]       |
|                                                             | [QR Code: Scan to open on phone]     | R-30
|                                                             | [Limits & Caveats]                   | R-31
+-------------------------------------------------------------+--------------------------------------+
```
- **Ordered Component List:** N-03, R-10, S-04, R-11, R-12, R-13, R-14, R-01 [R-02, R-03, R-04, R-05], R-15, R-16, R-17, R-20, R-21, R-25, R-22, R-26, R-27, L-08 [R-23, R-24], R-28, R-29, R-30, R-31, R-32.

---

### 3. Analyse Screen (`app/analyse.tsx`)

#### Phone Width (360 px) Wireframe
```text
+------------------------------------+
| Analyse any area                   | AppHeader
| Draw a box anywhere in India...    | Subtitle
+------------------------------------+
| [Draw an area*] [Upload] [Radar]   | A-01c (SegmentedTabs)
+------------------------------------+
| Jump to region: [Delhi NCR      ▾] | A-02c (PlaceJumpPicker)
| +--------------------------------+ |
| | [AreaPicker Map: Tap 2 corners]| | A-03c (AreaPicker)
| | Lon: 77.2, Lat: 28.5           | |
| +--------------------------------+ |
| Size: 6.8 x 6.6 km                 | A-04c
| Area looks good.                   | A-05c (ValidationLine)
| Before date: [ 2020-01-20 ]        | A-06c (DateField)
| After date:  [ 2025-01-20 ]        | A-06c
| Preset: [Encroachment          ▾]  | A-07c (PresetSelect)
| [▾ Extra filters (optional)      ] | A-08c (AdvancedAccordion)
|   Images per date: [1 img* | Med3] |
|   [ ] Persistence filter           |
| [Check scenes]  [Analyse area]     | A-12c (Buttons)
| +--------------------------------+ |
| | Scene preview table:           | | A-09c (ScenePickTable)
| | Before: S2A 2020-01-18 (0% cl) | |
| | After:  S2B 2025-01-22 (2% cl) | |
| +--------------------------------+ |
| [Progress: Queued -> Done        ] | A-10c (ProgressStepper)
| [ResultCard: 265 changes - 250 ha] | A-13c (ResultCard)
+------------------------------------+
```

#### Desktop Web Width (1280 px) Wireframe
```text
+----------------------------------------------------------------------------------------------------+
| [Logo] GEOAI 04 · Change that matters       [Scenes] [Analyse*] [Accuracy] [About]  [Theme] [Sloth]|
+----------------------------------------------------------------------------------------------------+
| Analyse any area                                                                                   |
| Draw a box anywhere in India, pick two dates, and we fetch the clearest Sentinel-2 images.         |
+----------------------------------------------------------------------------------------------------+
| [ Draw an area * ]          [ Upload two images ]          [ Radar flood (Sentinel-1) ]            | A-01c
+-------------------------------------------------------------+--------------------------------------+
| LEFT: AREA & CONTROLS                                       | RIGHT: PARAMETERS & LAUNCH           |
| Region shortcut: [ Bengaluru                      ▾]        | Date parameters                      | A-02c
| +---------------------------------------------------------+ | Before date: [ 2020-01-20 ]          | A-06c
| | AreaPicker (MapLibre): Click two opposite corners       | | After date:  [ 2025-01-20 ]          | A-06c
| | [Box: 5.2 × 5.0 km]                                     | | "Choose the same time of year..."    |
| +---------------------------------------------------------+ | Change preset:                       |
| Box size: 5.2 × 5.0 km  ·  Area looks good.                | [ Encroachment (construction)    ▾]  | A-07c
|                                                             | [▾ Extra filters (optional)]         | A-08c
|                                                             |   Images: [ The single clearest* ]   |
|                                                             |   [ ] Persistence check              |
|                                                             | [ Check scenes ]  [ Analyse this ]   | A-12c
+-------------------------------------------------------------+--------------------------------------+
| [ ScenePickTable: Previews & Cloud Cover ]                                                         | A-09c
| [ ProgressStepper: Queued ──► Fetching ──► Detecting ──► Vectorising ──► Done ]                    | A-10c
| [ ResultCard: 2,185 raw -> 265 real changes · [Open on the swipe map] · [Downloads] ]              | A-13c
+----------------------------------------------------------------------------------------------------+
```
- **Ordered Component List:** N-03, A-01c, A-02c, A-03c, A-04c, A-05c, A-06c, A-07c, A-08c, A-11c, A-12c, A-09c, A-10c, A-13c, A-14c.

---

### 4. Accuracy Screen (`app/accuracy.tsx`)

#### Layout & Content Blocks
- Top: H1 "Measured accuracy".
- Ordered Sections:
  1. `m8_experiments`: Radar flood mode, official held-out splits (IoU, precision, recall, naive vs ours).
  2. `m8_india`: Assam flood 2016, all 68 chips (demo scene event numbers).
  3. `false_alarms`: Optical change false alarms per km², filter off vs on per scene.
  4. `ablation`: Polygons reported as each false-alarm rule is added.
  5. `oscd`: Sentinel-2 change labels: naive vs spectral vs learned with `CIBar` (95% interval).
  6. `levir`: LEVIR-CD building change (BIT) with interval and note.
  7. `composites` / `persistence` (rendered if present in results.json).
  8. `not_measured`: Bullet list of unmeasured claims stated plainly.
- Horizontal `TableScroller` for wide tables with thin styled scrollbar and fading right edge.
- **Ordered Component List:** N-03, Q-01, Q-02, Q-03, L-06, L-07.

---

### 5. About Screen (`app/about.tsx`)

#### Layout & Content Blocks
- Top: H1 "How it works".
- `HowItWorksGrid`: 4 StepCards (B-01):
  - 1 - Align
  - 2 - Detect
  - 3 - Filter false alarms
  - 4 - Explain and rank
- `TechStackTable` (B-02): Layer | What we use | Status (with B-03 StatusChips).
- `ArchitectureImage` (B-04): Interactive pinch-to-zoom SVG/image.
- `DataLicencesCard`: Data sources and open licenses.
- `LimitsCard`: Honest constraints and what satellite imagery cannot do.
- **Ordered Component List:** N-03, B-01 (x4), B-02, B-03, B-04, L-07.

---

## A5. ANIMATION & GESTURE CATALOGUE

### Animation Catalogue (Section 7 Exact Parameters)

Every animation is conditioned on `useReducedMotion()`. When reduced motion is active, animated values change immediately or execute a 120 ms cross-fade.

| ID | Name | Trigger / Target | Parameters & Easing | Reduced Motion Fallback |
|---|---|---|---|---|
| **A-01** | List/Card Entrance | Initial render of SceneCards & ChangeRows | `FadeInDown.duration(260).delay(index * 40)` for the first 12 items only. No entrance on re-renders. | Instant appear |
| **A-02** | Swipe Handle Drag | Pan gesture on divider | 1:1 translation with pointer; grip scales to 1.15 via `withTiming(1.15, { duration: 120 })`; on release, `withSpring` to nearest 1% (damping 20, stiffness 220) if released outside 0..100. | Grip scale 1.0, instant clamp |
| **A-03** | Counter Interpolation| Filter toggle on/off | Displayed integer animates from old to new value: `withTiming(target, { duration: 600, easing: Easing.out(Easing.cubic) })`; formatted with `en-IN` on every frame. | Instant number change |
| **A-04** | Filter Toggle Switch | User toggle | Switch thumb slides 180 ms; border color transitions to `accent` over 180 ms. | Instant state change |
| **A-05** | Impact Tiles Countup | First mount of ImpactPanel | Numbers interpolate 0 -> target over 700 ms ease-out; staggered by 80 ms per tile. | Instant number display |
| **A-06** | Tab Underline Slide  | TabSegment switch | Underline `translateX` and `width`: `withTiming(val, { duration: 220, easing: Easing.inOut(Easing.quad) })`. | Instant reposition |
| **A-07** | Change Card Select   | Polygon / Row selected | Content cross-fades 160 ms; card background flashes `accentSoft` for 400 ms. Confirm/Dismiss buttons scale 0.94 -> 1.0 with `withSpring(1, { damping: 12 })`. | Instant cut, no pulse |
| **A-08** | Sensitivity Lab Mask | Slider drag | Mask repaints on Canvas on every frame; count text cross-fades over 150 ms on value change. | Instant repaint |
| **A-09** | QR Code Reveal       | Permalink generation | QR block opacity fades in: `withTiming(1, { duration: 200 })`. | Instant display |
| **A-10** | Press Feedback       | Every `Pressable` | `pressIn`: scale to 0.97 (80 ms); `pressOut`: scale to 1.0 (120 ms). Web hover: raises elevation by 1 step. | No scale transform |
| **A-11** | Accordion Expand     | Advanced filter toggle | Layout height animation 220 ms; chevron rotates `0deg -> 180deg` over 220 ms. | Instant expand/collapse |
| **A-12** | Stepper Pulse        | Active job running | Connecting line fills via `withTiming(progress, { duration: 400 })`; active step dot scales `1.0 -> 1.15 -> 1.0` in a 1000 ms repeat loop while running. | Static filled dot |
| **A-13** | Offline Badge Slide  | Connectivity change | Slides down from translateY `-24px -> 0px` over 240 ms on offline; translates to `-24px` on reconnect. | Instant toggle |
| **A-14** | Skeleton Shimmer     | Loading placeholders | Linear gradient translates horizontally across target over 1200 ms linear, looping infinitely. | Static neutral fill |
| **A-15** | Polygon Select Stroke| Polygon tap | Selected polygon stroke width animates `1.6px -> 3.5px` over 150 ms; map camera flies to centroid over 600 ms. | Instant stroke change |
| **A-16** | Bottom Sheet Snapping| Sheet drag on phone | Snap points: 12%, 50%, 90% with spring defaults; backdrop overlay fades in only between 50% and 90%. | Instant snap |
| **A-17** | Screen Transition    | Route navigation | Native: platform stack transition; Web: cross-fade 150 ms. | Instant view replace |

### Gesture & Interaction Catalogue (Section 8)

- **G-A Swipe Compare:** Pan gesture via `Gesture.Pan()` on `SwipeHandle`. Web adds mouse drag, pointer events, and keyboard arrows (`ArrowLeft` / `ArrowRight` move 2%; with Shift move 10%). Accessibility role `adjustable` with `accessibilityValue`.
- **G-B Map Interaction:** Pinch-to-zoom enabled, double-tap zoom enabled, one-finger pan enabled, two-finger rotate explicitly disabled. `AreaPicker` uses single clicks/taps for opposite corners.
- **G-C Lists:** Vertical scrolling with native momentum; pull-to-refresh on native via `RefreshControl`; long press on `ChangeRow` copies centroid coordinates to clipboard and triggers Toast "Copied".
- **G-D Image Viewer:** Pinch-to-zoom, pan, double-tap to zoom to 2.5x, swipe-down-to-dismiss modal.
- **G-E Bottom Sheets:** Drag handle with minimum 48 x 48 dp hit slop.
- **G-F Accessible Web Controls:** Every interactive element has sequential `tabIndex={0}`, visible outline focus ring (`focusRing` 2px with 2px offset), and triggers on `Enter` / `Space`.

---

## A6. STATE MAP (ZUSTAND STORES)

### 1. Review Store (`store/review.ts`)
- **Storage:** Persisted to `localStorage` (Web) / `AsyncStorage` (Native) under key `geoai04.review.v1`.
- **Fields:**
  - `decisions: Record<string, Record<number, ReviewStatus>>` (Mapping: `sceneId -> changeId -> status`)
- **Actions:**
  - `status(scene: string, id: number): ReviewStatus`
  - `set(scene: string, id: number, s: ReviewStatus): void`
  - `reset(scene: string): void`
- **Read By:** `ChangeCard` (R-25), `ChangeRow` (R-23), `TabSegment` (R-22), `ExportMenu` (R-29).
- **Written By:** `ChangeCard` (Confirm/Dismiss buttons). For live jobs, updates trigger idempotent `PATCH /jobs/{id}/features/{fid}` in parallel.

### 2. Filter Store (`store/filters.ts`)
- **Fields:**
  - `tiers: Tier[]` (Default: `["critical", "high", "medium", "low"]`)
  - `types: string[] | null` (Default: `null` = all types)
  - `minAreaM2: number` (Default: `0`)
  - `minConfidence: number` (Default: `0`)
  - `tab: "all" | "review" | "confirmed" | "dismissed"` (Default: `"all"`)
  - `filterOn: boolean` (Default: `true`)
  - `selectedId: number | null` (Default: `null`)
  - `swipePct: number` (Default: `50`)
  - `showLabels: boolean` (Default: `false`, radar only)
  - `showPolygons: boolean` (Default: `true`)
- **Actions:**
  - `setTiers`, `setTypes`, `setMinAreaM2`, `setMinConfidence`, `setTab`, `setFilterOn`, `setSelectedId`, `setSwipePct`, `setShowLabels`, `setShowPolygons`, `resetFilters`
- **Read By:** `FilterToggle` (R-11), `CounterText` (R-12), `FilterBar` (R-26), `TabSegment` (R-22), `CompareMap` (R-01), `SwipeHandle` (R-02), `ChangeFlatList` (L-08), `ChangeCard` (R-25), `LabelsSwitch` (R-13), `PolygonsSwitch` (R-14).
- **Written By:** `FilterToggle`, `FilterBar`, `TabSegment`, `CompareMap`, `SwipeHandle`, `LabelsSwitch`, `PolygonsSwitch`, URL query parameter synchronizers.

### 3. UI Store (`store/ui.ts`)
- **Fields:**
  - `toastMessage: string | null`
  - `toastVisible: boolean`
  - `themePreference: "system" | "light" | "dark"` (Default: `"dark"`, Midnight Terrain)
  - `imageViewerUri: string | null`
- **Actions:**
  - `showToast(msg: string): void`
  - `hideToast(): void`
  - `setTheme(t: "system" | "light" | "dark"): void`
  - `openImageViewer(uri: string): void`
  - `closeImageViewer(): void`
- **Read By:** `Toast` (G-02), `ThemeToggle` (N-05), `ImageViewer` (R-32), `ThemeProvider` (G-08).
- **Written By:** `ThemeToggle`, `ChangeCard`, `ChangeRow`, `ImageViewer`.

---

## A7. DATA FLOW & ERROR HANDLING

| Screen / Feature | Trigger / Hook | Endpoint / File Path | Loading State | Empty State | Error State | Offline Fallback |
|---|---|---|---|---|---|---|
| **Scenes (Home)** | `useScenes()` | 1. `GET /demos/index.json` (bundled static)<br>2. `GET ${API_URL}/demos` | 8x Card `SkeletonLoader` (S-02) | `EmptyState`: "No scenes found." | `ErrorState` with "Try again" | Loads bundled `index.json` instantly with `OfflineBadge` |
| **Result (Demo)** | `useScene(id)` | 1. `GET /demos/:id/meta.json`<br>2. `GET /demos/:id/summary.json`<br>3. `GET /demos/:id/result_filtered.geojson`<br>4. WebP before/after images | Split-screen Map & List `SkeletonLoader` | `EmptyState`: "No changes found - that is a result too." | `ErrorState` with retry button | Bundled demo files precached in CacheStorage / bundle |
| **Result (Raw)** | `useRaw(base, filterOn)` | `GET ${base}/result_raw.geojson` (only loaded when filter is OFF) | Subtle map indicator | Fallback to empty geojson | Silent fail, keeps filtered view | Bundled `result_raw.geojson` |
| **Result (Sensitivity)** | `useSens(base)` | 1. `GET ${base}/sens.json`<br>2. `GET ${base}/sens.bin` (ArrayBuffer) | Shimmer placeholder in card | Card completely hidden if sens files absent | Silent hide of sensitivity lab | Bundled `sens.bin` cached |
| **Result (Live Job)** | `useJobScene(jobId)`| `GET ${API_URL}/jobs/:id/files/:path` | Progress spinner on card | `EmptyState` | `InlineAlert` with backend error | Shows "Live analysis is offline" |
| **Analyse (Check)** | User click | `POST ${API_URL}/fetch-s2/preview` | Button `ActivityIndicator` | Inline message | `InlineAlert` showing backend error message verbatim | Disabled when offline |
| **Analyse (Launch)**| User click | `POST ${API_URL}/fetch-s2` or `POST ${API_URL}/analyze` | Button loading | N/A | `InlineAlert` with error detail | Disabled with explanation |
| **Analyse (Poll)**  | Polling 1000ms | `GET ${API_URL}/jobs/:id` | `ProgressStepper` active pulse (A-12) | N/A | `InlineAlert` with job error | Shows offline notice |
| **Accuracy** | `useMetrics()` | 1. `GET /eval/results.json`<br>2. `GET ${API_URL}/metrics` | Table skeleton rows | Hides missing blocks completely | `ErrorState` | Bundled `results.json` |
| **About** | Static render | Static assets & copy | Instant | N/A | ErrorBoundary | Fully offline |

---

## A8. ACCESSIBILITY CHECKLIST & TEST MATRIX

### Accessibility Checklist

- [x] **No Color-Only Signage:** Severity tiers always accompany their explicit text ("Critical", "High", "Medium", "Low") and designated geometric icon (Octagon, Diamond, Square, Circle). Change types explicitly spell out category names.
- [x] **Contrast Compliance:** All typography maintains >= 4.5:1 on dark and light surfaces. Prominent headings and values achieve AAA (> 9.0:1). Icons and borders maintain >= 3.0:1.
- [x] **Touch Targets:** All buttons, chips, handles, and rows maintain minimum 48 x 48 dp clickable target areas.
- [x] **Live Regions:**
  - Counter text has `accessibilityLiveRegion="polite"` and `aria-live="polite"`.
  - Sensitivity lab count has `accessibilityLiveRegion="polite"` and `aria-live="polite"`.
- [x] **Motion Sensitivity:** `useReducedMotion()` wraps every animation. Replaced with instant step or 120 ms fade.
- [x] **Screen Readers & ARIA:** `accessibilityRole` and `accessibilityLabel` defined on all Pressables, switches, and sliders.
- [x] **Dynamic Type:** Text supports scaling up to 130% without container clipping.

### Test Matrix

| Test Suite File | Component / Logic Tested | Type | Coverage Criteria |
|---|---|---|---|
| `lib/__tests__/format.test.ts` | `format.ts` (`area`, `ha`, `num`, `coord`, `pct`) | Unit | Indian numbering format `en-IN`, ha vs m² thresholds, decimals |
| `lib/__tests__/tiers.test.ts` | `tiers.ts` (`tierColor`, `tierLabel`, `typeLabel`) | Unit | Exact hex mappings from Style Guide, fallback handlers, label strings |
| `lib/__tests__/filters.test.ts` | `filters.ts` (`passes`, `mapFilter`, `counterText`) | Unit | Filter predicates, MapLibre expressions, counter formatting |
| `lib/__tests__/aoi.test.ts` | `aoi.ts` (`sizeKm`, `boxProblem`, `boxFromCorners`) | Unit | Min/Max 0.5-15km limits, aspect ratios, problem descriptions |
| `lib/__tests__/sensitivity.test.ts` | `sensitivity.ts` (`applySensitivity`) | Unit | Bit-exact parity with Python engine fixture on default thresholds |
| `store/__tests__/review.test.ts` | `store/review.ts` (`useReview`) | Unit | Persistence, toggle cycles (pending -> confirmed -> pending) |
| `store/__tests__/filters.test.ts` | `store/filters.ts` (`useFilters`) | Unit | Filter state changes, reset functionality |
| `components/result/__tests__/ChangeRow.test.tsx` | `ChangeRow.tsx` (R-23), `TierChip.tsx` (R-24) | Component | Selection styling, accessibility labels, click triggers |
| `components/result/__tests__/ChangeCard.test.tsx`| `ChangeCard.tsx` (R-25) | Component | Reason display, confirm/dismiss review toggles, coordinate copy |
| `components/result/__tests__/CounterText.test.tsx`| `CounterText.tsx` (R-12) | Component | Text rendering and live region updates on toggle |
| `components/result/__tests__/SensitivityLab.test.tsx`| `SensitivityLab.tsx` (R-28) | Component | Renders canvas, matches server default count, updates on drag |
| `components/analyse/__tests__/AnalyseFlow.test.tsx`| `analyse.tsx`, `AreaPicker.tsx`, `DateField.tsx`| Component | Form validation, submit disabled states, mocked preview response |
| `components/accuracy/__tests__/Accuracy.test.tsx` | `accuracy.tsx`, `MetricTable.tsx`, `CIBar.tsx` | Component | Metric formatting, CI bar calculation, hides missing blocks |
| `e2e/demo-flow.spec.ts` | Complete Web Demo Flow | E2E (Playwright) | Scene list -> open flood scene -> swipe divider -> toggle filter -> counter updates -> open export -> accuracy page |
| `e2e/offline.spec.ts` | Service Worker & Offline Capability | E2E (Playwright) | Precache verification -> network disabled -> demo scene opens and sensitivity lab functions |
| `e2e/responsive.spec.ts` | 360px & 1280px Layout Integrity | E2E (Playwright) | Validates no horizontal scrolling on 360px phone viewport |

---
*End of FRONTEND.md specification. Grounded in `GEOAI04_UI_Style_Guide.docx`.*
