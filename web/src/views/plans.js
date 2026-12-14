/* Screen "plans": moved out of legacy/app.js by tools/split_web_views.mjs (Phase 3 step 5). Code unchanged; loaded on first use (lazy, step 6); app.js calls each install function at the statement's original place. */
import { V, plansV9 } from '../legacy/app.js';
export function install_plans_1(){
V.plans=()=>plansV9();
}
