#!/usr/bin/env python3
"""convert_p_tags関数のデバッグ"""

from bs4 import BeautifulSoup

def convert_p_tags(soup):
    """
    EPUB本文内のすべての<p>タグを変換する
    <p *> → "　"（全角スペース1文字）
    </p> → <br/>
    変換後: "　"[元のテキスト]<br/>
    """
    # find_allの結果をリストにコピーして、変更中にコレクションが変更されないようにする
    p_tags = list(soup.find_all('p'))
    print(f"見つかった<p>タグの数: {len(p_tags)}")
    
    for i, p_tag in enumerate(p_tags):
        print(f"処理中: {i}番目, タグ: {p_tag}")
        # タグの内容を保持（子要素を含む）
        content = p_tag.decode_contents()
        print(f"  内容: '{content}'")
        # 新しい要素を作成：全角スペース + 元の内容 + <br/>
        new_content = f"　{content}<br/>"
        print(f"  新しい内容: '{new_content}'")
        # タグを置換
        p_tag.replace_with(BeautifulSoup(new_content, 'html.parser'))
        print(f"  置換後 soup: {str(soup)[:100]}...")
    
    return soup

# テスト
html5 = '<p>最初</p><p>二番目</p>'
soup5 = BeautifulSoup(html5, 'xml')
print(f"入力: {html5}")
print(f"パース後: {soup5}")
result5 = convert_p_tags(soup5)
print(f"最終出力: {str(result5)}")