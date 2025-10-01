from playwright.sync_api import sync_playwright
from dotenv import load_dotenv, find_dotenv
import time

_= load_dotenv(find_dotenv())

def search_spotify_music(query):
    """
    Pesquisa músicas no Spotify usando Playwright
    """
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)  # Mude para True para modo invisível
        page = browser.new_page()
        
        try:
            print(f"Pesquisando por: {query}")
            
            # Ir diretamente para a página de pesquisa
            page.goto("https://open.spotify.com/search")
            page.wait_for_load_state("networkidle")
            
            # Aguardar barra de pesquisa
            page.wait_for_selector("input[data-testid='search-input']", timeout=10000)
            
            # Pesquisar
            search_box = page.locator("input[data-testid='search-input']")
            search_box.fill(query)
            search_box.press("Enter")
            
            # Aguardar resultados
            time.sleep(3)
            
            # Tentar clicar na aba "Músicas" se existir
            try:
                songs_tab = page.locator("a[href*='/search/'][href*='/tracks']").first
                if songs_tab.is_visible():
                    songs_tab.click()
                    time.sleep(2)
            except:
                pass
            
            # Extrair resultados
            results = []
            
            # Aguardar elementos de música carregarem
            page.wait_for_selector("div[data-testid='tracklist-row'], .track-item", timeout=5000)
            
            # Localizar músicas
            songs = page.locator("div[data-testid='tracklist-row']")
            
            print(f"Encontradas {songs.count()} músicas")
            
            for i in range(min(10, songs.count())):
                try:
                    song = songs.nth(i)
                    
                    # Extrair título
                    title_elem = song.locator("a[href*='/track/']").first
                    title = title_elem.text_content() if title_elem.is_visible() else "Título não encontrado"
                    
                    # Extrair artista
                    artist_elem = song.locator("span a[href*='/artist/']").first
                    artist = artist_elem.text_content() if artist_elem.is_visible() else "Artista não encontrado"
                    
                    # Tentar extrair URL da música
                    link_elem = song.locator("a[data-testid='internal-track-link']").first
                    track_url = ""
                    if link_elem.is_visible():
                        track_url = link_elem.get_attribute("href")
                        if track_url:
                            track_url = f"https://open.spotify.com/intl-pt/track/{track_url}"
                    
                    result_text = f"{i+1}. {title} - {artist}"
                    if track_url:
                        result_text += f"\n   Link: {track_url}"
                    
                    results.append(result_text)
                    
                except Exception as e:
                    print(f"Erro ao processar música {i+1}: {e}")
                    continue
            
            return results
            
        except Exception as e:
            print(f"Erro geral: {e}")
            return [f"Erro ao pesquisar: {e}"]
            
        finally:
            browser.close()

if __name__ == '__main__':
    query = "trap treino academia"
    
    print("Pesquisando músicas de trap para treinar na academia...")
    print("=" * 50)
    
    results = search_spotify_music(query)
    
    if results:
        print("\n✅ Músicas encontradas:")
        for result in results:
            print(result)
            print("-" * 30)
    else:
        print("Nenhuma música encontrada.")
    
    print("\n Pesquisa concluída!")