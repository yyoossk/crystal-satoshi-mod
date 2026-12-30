クリスタル サトシMOD ソース一式
================================

このフォルダの build_all.sh を動かすと、いまの ROM と同じものができます。
（できあがり: build/クリスタル_サトシMOD.gbc）

■ 中身
  tools/   ビルド用の Python スクリプト（第10〜55弾）と build_all.sh
  base/    第7弾の IPS（第1〜9弾の内容。これを当てたものが土台）
  out/     ピカチュウフルカラーから取り出したタイルセット・ゆうれいの絵・空きフラグ表
  kit151/・kitgs/・kitev/  第57・61・62弾で使うキット
  kitfx/   第64弾で使う「クリスタル追加機能キット（全機能・60fps・バグ修正）」（この MOD に合わせて直したもの。直した所は「この MOD：」）
  play/    動作確認用のスクリプト（bot.py・hon.py・新しいゲームを始める ng2.py など）
  sameboy-harness/  動作確認に使う SameBoy ハーネス（gbrec・gblink のソースと Python の道具。gbrec_lt.c は戦闘の録画用）
  tests/   直すたびに使った確かめ用のスクリプト（フォルダは作業したときの名前のまま。中のパスは作業した環境のものなので、使うときは合わせる）
  run/release/jpzip.py  リリースの zip（日本語のファイル名が壊れない形）を作る道具
  ※ 第64弾から ROM は 4MB（MBC30）。キットのバンク $60〜$7B は $80〜$9B に ずらして いる

■ 自分で用意するもの（著作物のため入っていません）
  crystal/Pocket Monsters - Crystal Version (Japan).gbc   日本版クリスタル
  pkfc/pkfc.gbc                                            ポケットモンスターピカチュウフルカラー
  aka/Pocket Monsters - Aka (Japan) (SGB Enhanced).gb      ポケットモンスター赤（セリフの取り出し用）
  akafc/akafc.gbc                                          ポケットモンスター赤フルカラー（オープニングの移植元・第53弾）
  safref/ref.gbc                                           サファリゾーン入りの日本版クリスタル改造ロム（サファリのバトル部分の取り出し用・第28弾）
  ref/pokecrystal  https://github.com/pret/pokecrystal  3c813b0b4d82b39bf62185aceffb76fd6026c70b（make してできる pokecrystal.gbc と tools/lzcompress を使う）
  ref/pokered      https://github.com/pret/pokered      c5d8f2bdb34771527f0507e48e5f3a4308acd4d9（make もする。gfx/tilesets/*.2bpp と tools/pkmncompress を使う）
  ref/pokeyellow   https://github.com/pret/pokeyellow   ca1e8ba5c866e02cfa350ec9b3e5ce2e92f9ac39（make してできる pokeyellow.sym を使う）
  ※ make には RGBDS v1.0.4 を使いました（第52弾からはビルドにも rgbasm / rgblink を使います。PATH に置くか ref/rgbds1/ に置く）

■ ビルド
  Python 3 を入れて、
    bash tools/build_all.sh

■ 動作確認の環境を作る
    ./sameboy-harness/setup.sh build
    sh tools/setup_paths.sh      （play/ と tests/ のスクリプトは作業場所を古い場所に決めて書いてあるので、そこからこのフォルダへリンクを作る）
  （GitHub から SameBoy と rgbds を取ってきて bin/ を作る。Pillow と numpy も使う）

■ リリース用のファイルを作る
    python3 tools/make_release.py 144        （最後の弾の番号。build/p144.gbc と build/p144_mbc5.gbc から IPS を作り、当て直して確かめ、CRC32・SHA-1 を出す）
    cd run/release && python3 jpzip.py OUT.zip . "ポケットモンスター クリスタル カントー＆ジョウト"
