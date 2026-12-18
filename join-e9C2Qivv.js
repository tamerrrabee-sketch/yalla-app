import{V as e,a as i,t as l}from"./index-Csp-w3sM.js";function s(){e.join=()=>i(l("joinT"))+`<main class="stack"><div class="hero"><div class="xs b" style="letter-spacing:.06em;opacity:.85">${l("joinKick").toUpperCase()}</div><div class="h-display" style="font-size:22px;font-weight:700;margin-top:6px">${l("joinH")}</div><div class="small" style="margin-top:6px;opacity:.92">${l("joinD")}</div></div>
 <label class="f">${l("jName")}<input id="j-name" autocomplete="name"></label>
 <label class="f">${l("jPhone")}<input id="j-phone" type="tel" inputmode="tel" autocomplete="tel" placeholder="+20 1xx xxx xxxx" dir="ltr"></label>
 <label class="f">${l("jKind")}<select id="j-kind">${["guide","driver","camel","felucca","hotel","clinic","other"].map(a=>`<option value="${a}">${l("jk_"+a)}</option>`).join("")}</select></label>
 <label class="f">${l("jCity")}<input id="j-city" placeholder="${l("jCityPh")}"></label>
 <label class="f">${l("jLangs")}<input id="j-langs" placeholder="EN, DE, FR" dir="ltr"></label>
 <label class="f">${l("jLic")}<input id="j-lic" placeholder="${l("jLicPh")}"></label>
 <label class="check"><input type="checkbox" id="j-ok"> <span>${l("jOk")}</span></label>
 <button class="btn" data-act="joinSend">${l("jSend")}</button><div class="xs muted">${l("jNote")} <a href="#" data-act="go" data-v="privacy">${l("privT")}</a></div></main>`}export{s as install_join_1};
