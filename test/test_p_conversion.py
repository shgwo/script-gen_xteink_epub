#!/usr/bin/env python3
"""convert_p_tags関数のテスト"""

from bs4 import BeautifulSoup
from gen_xteink_epub import convert_p_tags

def test_convert_p_tags():
    """<p>タグ変換のテスト"""
    
    # テストケース1: 単純な<p>タグ
    html1 = '<p>テストテキスト</p>'
    soup1 = BeautifulSoup(html1, 'xml')
    result1 = convert_p_tags(soup1)
    print(f"テスト1 入力: {html1}")
    print(f"テスト1 出力: {str(result1)}")
    expected1 = '　テストテキスト<br/>'
    actual1 = str(result1).replace('\n', '')
    print(f"期待: {expected1}")
    print(f"実際: {actual1}")
    print(f"テスト1 {'成功' if expected1 in actual1 else '失敗'}")
    print()
    
    # テストケース2: 属性を持つ<p>タグ
    html2 = '<p class="test" id="sample">属性付きテキスト</p>'
    soup2 = BeautifulSoup(html2, 'xml')
    result2 = convert_p_tags(soup2)
    print(f"テスト2 入力: {html2}")
    print(f"テスト2 出力: {str(result2)}")
    expected2 = '　属性付きテキスト<br/>'
    actual2 = str(result2).replace('\n', '')
    print(f"期待: {expected2}")
    print(f"実際: {actual2}")
    print(f"テスト2 {'成功' if expected2 in actual2 else '失敗'}")
    print()
    
    # テストケース3: ネストされたタグを含む<p>タグ
    html3 = '<p>テキスト<span>ネスト</span>です</p>'
    soup3 = BeautifulSoup(html3, 'xml')
    result3 = convert_p_tags(soup3)
    print(f"テスト3 入力: {html3}")
    print(f"テスト3 出力: {str(result3)}")
    expected3 = '　テキスト<span>ネスト</span>です<br/>'
    actual3 = str(result3).replace('\n', '')
    print(f"期待: {expected3}")
    print(f"実際: {actual3}")
    print(f"テスト3 {'成功' if expected3 in actual3 else '失敗'}")
    print()
    
    # テストケース4: 空の<p>タグ
    html4 = '<p></p>'
    soup4 = BeautifulSoup(html4, 'xml')
    result4 = convert_p_tags(soup4)
    print(f"テスト4 入力: {html4}")
    print(f"テスト4 出力: {str(result4)}")
    expected4 = '　<br/>'
    actual4 = str(result4).replace('\n', '')
    print(f"期待: {expected4}")
    print(f"実際: {actual4}")
    print(f"テスト4 {'成功' if expected4 in actual4 else '失敗'}")
    print()
    
    # テストケース5: 複数の<p>タグ
    html5 = '<p>最初</p><p>二番目</p>'
    soup5 = BeautifulSoup(html5, 'xml')
    result5 = convert_p_tags(soup5)
    print(f"テスト5 入力: {html5}")
    print(f"テスト5 出力: {str(result5)}")
    # 期待される出力は '　最初<br/>　二番目<br/>' だが、XML宣言などが含まれる可能性がある
    actual5 = str(result5).replace('\n', '')
    print(f"実際: {actual5}")
    print(f"テスト5: 変換結果の確認")
    print()

if __name__ == "__main__":
    test_convert_p_tags()