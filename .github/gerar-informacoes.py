import html
import json
import re
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
from xml.etree import ElementTree as ET

BASE = 'https://superbancasbet.com.br'
OUT = Path('informacoes')
STATE = OUT / 'publicacoes.json'
TODAY = datetime.now(ZoneInfo('America/Sao_Paulo')).date().isoformat()

# Fila editorial: acrescente artigos originais e revise antes de publicar.
ARTIGOS = [
    ('identificar-links-suspeitos', 'Como identificar links suspeitos',
     'Aprenda a conferir endereços antes de abrir links recebidos por mensagem.', [
      ('Leia o endereço inteiro', 'Compare o domínio com o endereço que você conhece. Observe letras trocadas, hífens extras e extensões inesperadas. Um subdomínio pode parecer familiar, mas o domínio principal ser completamente diferente.'),
      ('Não confie apenas na aparência', 'Uma página pode copiar cores, nomes e ícones de outra. O cadeado do navegador indica uma conexão criptografada, mas não comprova que o responsável pelo site é confiável.'),
      ('Confirme por outro canal', 'Em caso de dúvida, digite o endereço já conhecido no navegador em vez de seguir a mensagem. Nunca informe senha ou código de verificação para confirmar a autenticidade de um link.')]),
    ('proteger-senhas', 'Como proteger suas senhas na internet', 'Boas práticas para manter suas contas digitais mais seguras.', [
      ('Use senhas exclusivas', 'Evite repetir a mesma senha em contas diferentes. Uma senha longa e única reduz o risco de que o vazamento de um serviço afete os demais.'),
      ('Adote um gerenciador confiável', 'Um gerenciador de senhas pode armazenar e gerar combinações diferentes para cada cadastro. Proteja o acesso ao gerenciador com uma senha mestra exclusiva.'),
      ('Reforce a autenticação', 'Ative a verificação em duas etapas quando disponível. Guarde os códigos de recuperação em local seguro e não compartilhe códigos recebidos por SMS ou aplicativo.')]),
    ('limpar-cache-navegador', 'Quando limpar o cache do navegador', 'Entenda o cache e saiba como resolver problemas comuns de carregamento.', [
      ('O que é o cache?', 'O navegador guarda cópias temporárias de arquivos, como imagens e estilos, para tornar futuras visitas mais rápidas. Às vezes, uma cópia antiga pode impedir que uma página atualizada apareça corretamente.'),
      ('Faça um teste simples', 'Atualize a página e tente abri-la em uma janela privativa. Caso o problema desapareça, pode haver relação com arquivos armazenados ou extensões do navegador.'),
      ('Limpe apenas o necessário', 'Nas configurações de privacidade, selecione imagens e arquivos em cache. Apagar cookies também pode desconectar contas, então evite essa opção se não for necessária.')]),
    ('golpes-whatsapp', 'Como reconhecer golpes pelo WhatsApp', 'Identifique pedidos suspeitos e mensagens que tentam induzir decisões apressadas.', [
      ('Desconfie da urgência', 'Mensagens que exigem transferências imediatas ou ameaçam bloquear uma conta podem tentar impedir que você verifique as informações. Pare e analise antes de responder.'),
      ('Verifique o remetente', 'Foto de perfil e nome não comprovam identidade. Se a mensagem parecer vir de alguém conhecido, confirme por telefone ou por um contato já salvo.'),
      ('Proteja seus códigos', 'Não compartilhe o código de registro do WhatsApp. Caso receba solicitações suspeitas, evite abrir anexos desconhecidos e utilize os recursos de denúncia e bloqueio do aplicativo.')]),
    ('atualizar-navegador', 'Por que manter o navegador atualizado', 'Saiba por que as atualizações são importantes para segurança e compatibilidade.', [
      ('Correções de segurança', 'Atualizações corrigem problemas descobertos no software. Manter versões antigas por muito tempo pode deixar o dispositivo exposto a falhas já corrigidas.'),
      ('Use fontes oficiais', 'Procure a opção de atualização nas configurações do navegador ou na loja oficial do sistema. Não instale arquivos oferecidos em pop-ups que afirmam que seu navegador está desatualizado.'),
      ('Reinicie quando necessário', 'Algumas atualizações só entram em vigor depois de fechar e abrir novamente o navegador. Verifique se o aviso de atualização desapareceu após reiniciar.')]),
    ('privacidade-cookies', 'Entenda cookies e privacidade digital', 'Conheça a diferença entre cookies de sessão e preferências de navegação.', [
      ('Para que servem cookies?', 'Cookies são pequenos dados guardados pelo navegador. Podem manter uma sessão iniciada, lembrar preferências ou ajudar serviços a entender o uso de páginas.'),
      ('Controle as permissões', 'Nas configurações do navegador, examine as opções de cookies e bloqueio de rastreamento. Considere restringir categorias não necessárias quando o site oferecer essa escolha.'),
      ('Em dispositivos compartilhados', 'Encerre sua sessão ao terminar e evite salvar senhas. A navegação privativa limita determinados registros locais, mas não torna suas atividades anônimas na internet.')]),
    ('pagina-nao-carrega', 'O que fazer quando uma página não carrega', 'Um roteiro simples para diagnosticar falhas de conexão ou navegador.', [
      ('Teste a conexão', 'Abra outro endereço conhecido. Se vários sites falharem, verifique o Wi-Fi ou os dados móveis. Se somente uma página apresentar erro, o problema pode estar no próprio serviço.'),
      ('Confira o endereço', 'Erros de digitação podem levar a páginas inexistentes ou a outros domínios. Revise o endereço e tente novamente sem ignorar alertas de segurança.'),
      ('Registre o erro', 'Anote a mensagem exibida, o horário e o tipo de dispositivo. Esses detalhes ajudam o responsável pelo atendimento a entender o problema sem solicitar dados confidenciais.')]),
    ('permissoes-navegador', 'Como controlar permissões do navegador', 'Aprenda a revisar acesso a câmera, localização e notificações.', [
      ('Permita apenas o necessário', 'Um site pode solicitar acesso à localização, microfone ou câmera. Antes de aceitar, avalie se a função que está usando realmente depende dessa permissão.'),
      ('Revise autorizações antigas', 'Abra as configurações de permissões de sites no navegador. Localize endereços desconhecidos e revogue permissões que não utiliza mais.'),
      ('Notificações inesperadas', 'Se começar a receber alertas de páginas desconhecidas mesmo fora delas, revise as permissões de notificações. Evite clicar em avisos alarmistas que peçam instalação de software.')]),
    ('conta-comprometida', 'Primeiras medidas se uma conta for comprometida', 'Passos gerais para recuperar o controle de uma conta digital.', [
      ('Use um dispositivo confiável', 'Acesse o serviço pelo endereço conhecido e troque a senha por uma combinação exclusiva. Se não conseguir entrar, use apenas o procedimento oficial de recuperação.'),
      ('Revise as sessões', 'Se o serviço oferecer essa opção, encerre sessões desconhecidas e confira alterações no e-mail e telefone cadastrados. Ative a autenticação em duas etapas.'),
      ('Guarde registros e busque ajuda', 'Salve comprovantes e avisos importantes sem compartilhar códigos ou senhas. Se houver movimentações financeiras desconhecidas, procure seu banco imediatamente pelos canais oficiais.')]),
    ('seguranca-wifi', 'Cuidados ao usar redes Wi-Fi públicas', 'Veja como reduzir riscos de privacidade em conexões compartilhadas.', [
      ('Confirme o nome da rede', 'Redes abertas podem ter nomes semelhantes aos de estabelecimentos conhecidos. Pergunte ao responsável pelo local qual é a rede correta antes de conectar.'),
      ('Evite operações sensíveis', 'Prefira uma conexão móvel ou outra rede confiável para acessar informações financeiras ou fazer alterações importantes em suas contas.'),
      ('Desative conexões automáticas', 'Evite que o dispositivo se conecte automaticamente a redes abertas. Ao sair de um local público, remova a rede salva se não pretende utilizá-la novamente.')]),
]

CSS = 'body{margin:0;background:#f5f5f1;color:#1c211e;font:17px/1.65 system-ui,sans-serif}main{max-width:760px;margin:auto;padding:28px 20px 64px}header{display:flex;flex-wrap:wrap;gap:16px;border-bottom:1px solid #d6d5cb;padding-bottom:16px}a{color:#765613;text-underline-offset:3px}h1{font-size:clamp(28px,5vw,42px);line-height:1.15}h2{font-size:23px;line-height:1.3}article,li{margin:22px 0}small{color:#555}footer{border-top:1px solid #d6d5cb;padding-top:20px;margin-top:40px}'
esc = html.escape

def page(title, desc, url, body):
    return f'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)} | Informações</title><meta name="description" content="{esc(desc, quote=True)}"><link rel="canonical" href="{esc(url, quote=True)}"><meta name="robots" content="index,follow"><style>{CSS}</style></head><body><main><header><a href="/">Página inicial</a><a href="/informacoes/">Central de informações</a></header>{body}<footer>Guias de segurança e navegação digital.</footer></main></body></html>'''

if OUT.exists() and not STATE.exists():
    raise SystemExit('A pasta informacoes já existe e não pertence a esta automação. Nenhum arquivo foi alterado.')
state = json.loads(STATE.read_text(encoding='utf-8')) if STATE.exists() else []
known = {item['slug'] for item in state}
slugs = [a[0] for a in ARTIGOS]
assert len(set(slugs)) == len(slugs) and all(re.fullmatch('[a-z0-9]+(?:-[a-z0-9]+)*', s) for s in slugs), 'Slugs inválidos ou repetidos'
if any(item['date'] == TODAY for item in state):
    print('Já houve publicação hoje. Nenhuma alteração.')
    raise SystemExit(0)
next_article = next((a for a in ARTIGOS if a[0] not in known), None)
if next_article is None:
    print('Fila concluída. Acrescente novos artigos originais à lista ARTIGOS.')
    raise SystemExit(0)
slug, title, desc, sections = next_article
url = f'{BASE}/informacoes/{slug}/'
folder = OUT / slug
if folder.exists():
    raise SystemExit('Pasta de artigo já existente. Nenhum arquivo foi sobrescrito.')
folder.mkdir(parents=True)
body = f'<article><h1>{esc(title)}</h1><small>Publicado em <time datetime="{TODAY}">{TODAY[8:10]}/{TODAY[5:7]}/{TODAY[:4]}</time></small><p>{esc(desc)}</p>'
body += ''.join(f'<h2>{esc(h)}</h2><p>{esc(p)}</p>' for h,p in sections)
body += '</article><p><a href="/informacoes/">Ver todos os guias</a></p><p>Leitura complementar: <a href="https://cartilha.cert.br/">Cartilha de Segurança para Internet (CERT.br)</a>.</p>'
(folder/'index.html').write_text(page(title, desc, url, body), encoding='utf-8')
state.append({'slug': slug, 'title': title, 'description': desc, 'date': TODAY})
links = ''.join(f'<li><a href="/informacoes/{esc(item["slug"])}/">{esc(item["title"])}</a><p>{esc(item["description"])}</p></li>' for item in reversed(state))
(OUT/'index.html').write_text(page('Central de informações', 'Guias de privacidade, segurança e navegação digital.', BASE+'/informacoes/', '<h1>Central de informações</h1><p>Orientações práticas sobre segurança e navegação digital.</p><ul>'+links+'</ul>'), encoding='utf-8')
ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
ET.register_namespace('',ns)
root = ET.Element(f'{{{ns}}}urlset')
for loc,date in [(BASE+'/informacoes/', TODAY)]+[(BASE+'/informacoes/'+i['slug']+'/',i['date']) for i in state]:
    node=ET.SubElement(root, f'{{{ns}}}url')
    ET.SubElement(node,f'{{{ns}}}loc').text=loc
    ET.SubElement(node,f'{{{ns}}}lastmod').text=date
ET.ElementTree(root).write(OUT/'sitemap.xml', encoding='utf-8', xml_declaration=True)
STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print('Publicado:', url)
