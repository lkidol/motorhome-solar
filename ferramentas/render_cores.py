"""Gera as prévias WebP do Atelier no cenário de estrada com o site local em :3000."""
import base64
from pathlib import Path
from shutil import which

from playwright.sync_api import sync_playwright

SITE = Path(__file__).resolve().parents[1] / "site"
# Executado somente na cópia em memória do módulo do configurador.
CAPTURA = """
window.foto = (cor,noite) => {
    anim=null;
    CFG.pintura=cor;
    aplicaCfg(false);
    if(EST.noite!==noite) setNoite(noite);
    Object.assign(EST,{interna:noite,drl:true,posicao:true,farol:noite?'baixo':'off'});
    aplicaLuzes(performance.now());
    camera.position.set(-9.6,2.15,-8.4);
    controls.target.set(-0.4,1.2,0);
    controls.update();
    camera.fov=24;
    camera.updateProjectionMatrix();
    renderer.toneMappingExposure=noite?2.05:1.27;
    renderer.render(scene,camera);
    return renderer.domElement.toDataURL('image/webp',0.94).split(',')[1];
};
window.cores = PINTURAS.map(p=>p.id);
"""


def render():
    html = (SITE / "configurador.html").read_text(encoding="utf-8")
    # A câmera e a luz são fixas para comparar acabamentos sem animações.
    html = html.replace("requestAnimationFrame(loop);", "")
    end = html.rindex("</script>")
    html = html[:end] + CAPTURA + html[end:]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=which("chromium"))
        page = browser.new_page(viewport={"width": 1280, "height": 720}, reduced_motion="reduce")
        page.set_default_timeout(180000)
        page.route("**/configurador.html?vitrine",
                   lambda route: route.fulfill(body=html, content_type="text/html"))
        page.goto("http://localhost:3000/configurador.html?vitrine")
        page.wait_for_selector(".ambiente[aria-busy=false]")
        if page.get_attribute(".ambiente", "data-atual") != "serra":
            raise RuntimeError("O panorama de estrada não carregou.")
        page.evaluate("()=>window.__MODELOS_PRONTOS.then(()=>true)")
        for noite in (False, True):
            for cor in page.evaluate("window.cores"):
                nome = cor + ("_noite" if noite else "")
                data = page.evaluate("([cor,noite])=>window.foto(cor,noite)", [cor, noite])
                arquivo = SITE / "img" / (nome + ".webp")
                arquivo.write_bytes(base64.b64decode(data))
                print(arquivo)
        browser.close()


if __name__ == "__main__":
    render()
