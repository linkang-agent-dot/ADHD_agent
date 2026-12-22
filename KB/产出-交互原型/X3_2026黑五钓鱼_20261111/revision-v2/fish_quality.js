// Color authority: frozen X3 FishingGameQualityArt.LabelColor/SetFrame.
const FISH_QUALITY=__QUALITY_PALETTE__;
function fishQuality(q){return FISH_QUALITY[q]||FISH_QUALITY[1]}
function fishQualityFrame(q){return 'x3_item_frame_'+fishQuality(q).frame}
