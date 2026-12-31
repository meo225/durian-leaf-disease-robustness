"""Tạo slides/index.html từ nội dung trong file này, khung trang ở khung.html và sơ đồ ở so_do.py.

    python slides/tao_slide.py

Sửa nội dung slide ở đây, đừng sửa thẳng index.html. Kiểu dáng nằm ở style.css.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from so_do import hai_huong, quy_trinh

XIANG = 'https://doi.org/10.3389/fpls.2026.1826962'
PEI = 'https://arxiv.org/abs/1810.05552'
DLDD = 'https://doi.org/10.1016/j.displa.2026.103451'
MEND = 'https://doi.org/10.1016/j.dib.2025.111845'
INC = 'https://arxiv.org/abs/1903.12261'
SWIN = 'https://arxiv.org/abs/2103.14030'
TA = 'https://arxiv.org/abs/2103.10158'


def link(label, url):
    return f'<a href="{url}" target="_blank" rel="noopener">{label}</a>'


def speaker_notes(notes):
    """Lời thuyết trình, ẩn trên slide, hiện ở ô ghi chú và ở chế độ diễn giả.

    `notes` là danh sách khối ý, mỗi khối là danh sách câu. Mỗi câu nằm một dòng, các khối cách nhau một dòng trống.
    """
    blocks = ([b] if isinstance(b, str) else b for b in notes)
    return '  <aside class="notes">' + ''.join('<div class="blk">' + ''.join(f'<p>{x}</p>' for x in b) + '</div>' for b in blocks) + '</aside>\n'


def points(content):
    """Một câu thì giữ nguyên, nhiều ý (danh sách) thì thành gạch đầu dòng."""
    return content if isinstance(content, str) else '<ul>' + ''.join(f'<li>{x}</li>' for x in content) + '</ul>'


def slide(section, toc, title, lead, body, end, notes, rq=''):
    """Một slide nội dung: tiêu đề, câu dẫn, phần chính, câu chốt. `section` là số thứ tự mục trên thanh điều hướng, `toc` là tên ngắn ở mục lục."""
    badge = f'<span class="rq">{rq}</span>' if rq else ''
    if rq:  # slide của một câu hỏi nghiên cứu: tiêu đề là nguyên văn câu hỏi
        title = re.sub('<[^>]+>', '', dict(RQS)[rq])
    end = f'    <div class="end">{points(end)}</div>\n' if end else ''
    lead_html = f'    <div class="lead">{points(lead)}</div>\n' if lead else ''
    return f'''<section class="slide" data-sec="{section}" data-title="{toc}">
  <div class="body k">
    <div class="h{" long" if len(title) > 60 else ""}">{badge}{title}</div>
{lead_html}{body}
{end}  </div>
{speaker_notes(notes)}</section>

'''


COVER_PHOTOS = ('sach brightness_dark color_cast blur contrast_high contrast_low glare shadow noise lowlight lowres brightness_bright sach '
                'motion_blur brightness_dark jpeg lowlight contrast_high contrast_low glare color_cast sensor_noise blur shadow sach').split()


def cover(toc, group, body, notes):
    """Trang bìa và trang cảm ơn: nền là một lá sầu riêng ở nhiều tình trạng ảnh."""
    photos = ''.join(f'<img src="assets/img/s_{name}.jpg" alt="">' for name in COVER_PHOTOS)
    return f'''<section class="slide cover" data-title="{toc}" data-group="{group}">
  <div class="photos">{photos}</div>
  <div class="shade"></div>
{body}
{speaker_notes(notes)}</section>

'''


def tiles(items, cols, style=''):
    return (f'    <div class="tiles" style="grid-template-columns:repeat({cols},1fr);{style}">'
            + ''.join(f'<figure><img src="assets/img/{name}.jpg" alt="">{caption}</figure>' for name, caption in items) + '</div>')


def bars(rows, scale, label_width, cls=''):
    """Biểu đồ thanh ngang. Mỗi dòng là (tên, giá trị, chữ hiển thị, lớp màu); `scale` là số pixel cho một đơn vị."""
    return f'<div class="bars kb {cls}" style="grid-template-columns:{label_width}px 1fr">' + ''.join(
        f'<span>{name}</span><div class="v"><i class="{color}" style="width:{value * scale:.0f}px"></i><b>{shown}</b></div>' for name, value, shown, color in rows) + '</div>'


SLIDES = []
SLIDES.append(cover('Trang bìa', 'Mở đầu', '''  <div class="title">
    <div class="school">Trường Đại học Công nghệ Thông tin - Đại học Quốc gia TP.HCM<br><b>Đồ án môn học CS406 - Xử lý ảnh và Ứng dụng</b> &nbsp;|&nbsp; Lớp: CS406.R12</div>
    <div>
      <div class="kicker">Báo cáo cuối kỳ</div>
      <h1>Nghiên cứu ảnh hưởng của các kỹ thuật xử lý ảnh đến khả năng nhận diện bệnh trên lá sầu riêng trong điều kiện chất lượng ảnh biến đổi</h1>
    </div>
    <div class="people">
      <div>Giảng viên hướng dẫn:<br><b>ThS. Cáp Phạm Đình Thăng</b></div>
      <div>Nhóm 6:<br><b>Vũ Thị Ngọc Mai - 23520913<br>Lê Hoàng Thái - 23521416</b></div>
    </div>
  </div>''',
           [['Em chào thầy và các bạn.',
             'Nhóm em là nhóm 6, gồm hai thành viên là Ngọc Mai và Hoàng Thái.'],
            ['Đề tài của nhóm em xoay quanh một câu hỏi khá thực tế: khi ảnh chụp lá sầu riêng bị kém chất lượng thì mô hình phân loại bệnh bị ảnh hưởng đến đâu.',
             'Từ đó, nhóm em so sánh hai cách khắc phục.',
             'Cách thứ nhất là xử lý ảnh trước khi đưa vào mô hình, còn cách thứ hai là huấn luyện lại chính mô hình.']]))

SLIDES.append(slide(0, 'Giới thiệu bài toán', 'Giới thiệu bài toán',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 1.25fr;gap:28px;align-items:stretch">
        <div class="box"><h3>Bối cảnh</h3><ul><li>Mô hình thường được huấn luyện và đánh giá trên <b>ảnh rõ nét</b></li><li>Ảnh chụp ngoài vườn có thể bị <b>mờ, thiếu sáng, nhiễu, nén</b> nên mô hình dễ nhận diện sai</li></ul></div>
        <div class="box g"><h3>Định nghĩa bài toán</h3><ul><li><b>Đầu vào</b>: ảnh màu lá sầu riêng 224×224 (sạch hoặc đã suy giảm)</li><li><b>Đầu ra</b>: một trong 5 lớp bên dưới</li><li><b>Mục tiêu</b>: đo mức giảm khi ảnh suy giảm và so sánh các cách khắc phục</li></ul></div>
    </div>
    <div class="intro-pics">''' + tiles([('s_sach', '<b>Ảnh rõ</b>'), ('s_blur', 'Mờ'), ('s_lowlight', 'Thiếu sáng'), ('s_noise', 'Nhiễu')], 2, 'gap:6px 10px') + '''<div class="sep"></div><img class="lop" src="assets/img/nam_lop.jpg" alt="Năm lớp"></div>''',
           [f'{link("Quantifying the reliability gap in cross-domain plant disease classification (2026)", XIANG)}: ResNet-50 phân loại <b>21 lớp bệnh trên nhiều loại cây</b> như cà chua, ngô, khoai tây, giảm từ <b>99,73%</b> trên ảnh phòng thí nghiệm còn <b class="r">32,05%</b> trên ảnh thực địa'],
           [['Em xin bắt đầu từ bối cảnh của bài toán.',
             'Các mô hình phân loại bệnh lá thường được huấn luyện và đánh giá trên ảnh rõ nét.',
             'Nhưng khi đem ra vườn, ảnh chụp bằng điện thoại có thể bị mờ, thiếu sáng, nhiễu hoặc bị nén.',
             'Dấu hiệu bệnh vì thế khó nhìn hơn, và mô hình dễ đoán sai.'],
            ['Nghiên cứu “Quantifying the reliability gap in cross-domain plant disease classification” năm 2026 cho thấy rõ điều này.',
             'Nghiên cứu huấn luyện ResNet-50 trên PlantVillage, là bộ ảnh chụp trong điều kiện có kiểm soát, rồi đem thử trên PlantDoc, là bộ ảnh chụp ngoài thực địa.',
             'Thí nghiệm này không làm trên một loại cây riêng.',
             'PlantVillage có 14 loại cây với 38 lớp, nhưng nhóm tác giả chỉ giữ 21 lớp bệnh có ở cả hai bộ, thuộc nhiều loại cây trồng, trong đó bài báo nêu tên cà chua, ngô và khoai tây.',
             'Độ chính xác giảm từ 99,73% xuống còn 32,05%, tức mất khoảng 67,7 điểm phần trăm.'],
            ['Đáng lo hơn, độ tin cậy trung bình của mô hình trên PlantDoc vẫn khoảng 79,76%.',
             'Độ tin cậy ở đây là MSP, tức maximum softmax probability.',
             'Với mỗi ảnh, mô hình cho ra xác suất của 21 lớp, và MSP là xác suất lớn nhất, ứng với lớp mà mô hình chọn.',
             'Con số 79,76% là MSP lấy trung bình trên các ảnh PlantDoc.',
             'Tức là mô hình chỉ đoán đúng khoảng một phần ba số ảnh, nhưng trung bình vẫn tin khoảng 80% là mình đúng.',
             'Nghĩa là độ chính xác cao trên ảnh sạch chưa đủ để nói mô hình dùng được ngoài vườn.'],
            ['Để giải thích mức giảm, bài báo làm hai phân tích, nhưng cả hai đều dừng ở mức mô tả.',
             'Thứ nhất, bài đo 17 đặc trưng ảnh mức thấp như màu, độ sáng, cạnh, kết cấu và tỉ lệ diện tích lá trong ảnh, rồi so giữa hai bộ.',
             'Khác biệt lớn nhất nằm ở độ bão hòa màu, mật độ cạnh ở viền ảnh và tỉ lệ diện tích lá.',
             'Thứ hai, bài dùng Grad-CAM trên một số ảnh minh họa và thấy vùng chú ý chuyển từ vết bệnh sang nền ảnh.'],
            ['Tuy nhiên, bài không làm thí nghiệm thay đổi riêng từng yếu tố rồi đo lại độ chính xác.',
             'Vì vậy mức giảm 67,7 điểm vẫn là tác động gộp của nhiều thay đổi cùng lúc, từ nền ảnh, ánh sáng, thiết bị chụp cho đến chất lượng ảnh.',
             'Riêng phần do chất lượng ảnh như mờ, nhiễu hay nén gây ra thì chưa được tách ra.',
             'Nhóm em chọn đúng chỗ này: tách riêng yếu tố chất lượng ảnh bằng thí nghiệm có kiểm soát.'],
            ['Ở phần hình, bốn ảnh bên trái là cùng một chiếc lá, gồm ảnh gốc và ba phiên bản được mô phỏng mờ, thiếu sáng và nhiễu.',
             'Bên phải là năm lớp mà mô hình cần phân loại.'],
            ['Phát biểu thành bài toán thì đầu vào là một ảnh màu lá sầu riêng kích thước 224×224, có thể là ảnh sạch hoặc ảnh đã bị suy giảm.',
             'Đầu ra là một trong năm lớp: đốm tảo, rầy gây hại, lá khỏe, cháy lá và đốm Phomopsis.',
             'Mục tiêu là đo xem macro F1 giảm bao nhiêu khi ảnh suy giảm, rồi so sánh các cách khắc phục.']]))

RQS = qs = [('RQ1', 'Khi chất lượng ảnh suy giảm, kết quả phân loại bệnh lá sầu riêng bị <b>ảnh hưởng ở mức độ nào</b>?'),
      ('RQ2', 'Để khắc phục ảnh hưởng đó, <b>xử lý ảnh</b> hay <b>huấn luyện lại</b> mô hình mang lại hiệu quả cao hơn?'),
      ('RQ3', 'Trong hướng xử lý ảnh, chọn kỹ thuật <b>theo từng ảnh</b> có hiệu quả hơn dùng một kỹ thuật cho mọi ảnh không?'),
      ('RQ4', 'Các kết quả trên có còn đúng khi gặp <b>kiểu suy giảm mới</b> hoặc ảnh từ <b>nguồn khác</b> không?')]
SLIDES.append(slide(0, 'Nghiên cứu liên quan', 'Nghiên cứu liên quan',
           [f'{link("<b>DurianLSNet (2026)</b>", DLDD)}: mô hình nhẹ đạt độ chính xác <b>93,82%</b> trên tập kiểm tra của chính bộ ảnh đã dùng để huấn luyện, một ca sai được ghi nhận do <b>thiếu sáng</b>',
            f'{link("<b>ImageNet-C (2019)</b>", INC)}: <b>15 kiểu</b> suy giảm, mỗi kiểu <b>5 mức</b>, trên ảnh tự nhiên<span class="use">Mẫu thiết kế bộ ảnh suy giảm theo kiểu và mức; 4 kiểu được dùng làm kiểm tra kiểu chưa thấy</span>',
            f'{link("<b>Effects of image degradations to CNN-based image classification (2018)</b>", PEI)}: suy giảm ảnh làm giảm độ chính xác của CNN, <b>huấn luyện trên ảnh suy giảm</b> hiệu quả hơn chỉ xử lý ảnh<span class="use">Gợi ý so sánh hai hướng khắc phục: xử lý ảnh và huấn luyện lại mô hình</span>'],
           '    <div class="gap"><b>Khoảng trống:</b> các xu hướng trên chủ yếu được xác lập với ảnh tự nhiên. Với bệnh lá sầu riêng, nơi dấu hiệu bệnh nhỏ và khó phân biệt, cần kiểm tra lại:<ul><li><b>Mức ảnh hưởng</b> của từng kiểu và mức suy giảm đến từng lớp bệnh</li><li><b>Hiệu quả tương đối</b> của xử lý ảnh và huấn luyện lại, so trong cùng một giao thức</li></ul></div>', '',
           [['Vậy vì sao nhóm em không làm tiếp trên PlantVillage và PlantDoc mà chuyển sang lá sầu riêng?',
             'Có ba lý do.'],
            ['Thứ nhất, cặp PlantVillage và PlantDoc thay đổi quá nhiều yếu tố cùng lúc, nên dù làm tiếp trên cặp này cũng không tách được phần do chất lượng ảnh.',
             'Muốn tách riêng, nhóm em cần giữ nguyên lá và nhãn, chỉ làm suy giảm ảnh, rồi đo lại.'],
            ['Thứ hai, PlantVillage chụp từng lá trên nền đơn giản và mô hình đã đạt gần 100%, nên không giống ảnh thực tế.',
             'Còn DurianLDD được chụp ngay trong vườn, thấy cả cành và nền vườn, nhãn do chuyên gia nông nghiệp gán.',
             'Làm suy giảm trên ảnh vườn thật thì kết quả gần với tình huống người trồng chụp bằng điện thoại hơn.'],
            ['Thứ ba, sầu riêng là cây trồng quan trọng ở Việt Nam, và dấu hiệu bệnh trên lá, như vết rầy chích, rất nhỏ nên dễ mất khi ảnh kém.',
             'Ngoài ra, sầu riêng có thêm bộ Mendeley chụp ở nơi khác, nên nhóm em vẫn kiểm tra được việc đổi nguồn ảnh trên cùng một loại cây, giống tinh thần của nghiên cứu vừa nêu.'],
            ['Để thiết kế thí nghiệm trên lá sầu riêng, nhóm em dựa trên ba nghiên cứu chính, và mỗi nghiên cứu đóng góp một phần.'],
            ['Nghiên cứu đầu tiên là DurianLSNet.',
             'Đây là một mô hình nhẹ, khoảng 1,2 triệu tham số, nhận diện 5 lớp bệnh trên bộ 4.437 ảnh.',
             'Mô hình đạt 93,82%, nhưng con số này đo trên tập kiểm tra tách ra từ chính bộ ảnh đó, tức ảnh kiểm tra cùng nguồn với ảnh huấn luyện.',
             'Bài báo cũng ghi nhận một ca đoán sai do thiếu sáng.',
             'Bộ ảnh của nghiên cứu này cũng chính là bộ dữ liệu chính của nhóm em.'],
            ['Nghiên cứu thứ hai là ImageNet-C, với 15 kiểu suy giảm, mỗi kiểu 5 mức, trên ảnh tự nhiên.',
             'Nhóm em mượn cách thiết kế theo kiểu và mức này để dựng bộ ảnh suy giảm cho lá sầu riêng.',
             'Ngoài ra, nhóm em giữ riêng 4 kiểu của bộ này để kiểm tra trên kiểu chưa thấy.'],
            ['Nghiên cứu thứ ba là “Effects of image degradations to CNN-based image classification”, công bố năm 2018.',
             'Nghiên cứu này cho thấy huấn luyện trên ảnh suy giảm hiệu quả hơn chỉ xử lý ảnh.',
             'Từ kết quả này, nhóm em đặt hai hướng khắc phục cạnh nhau để so sánh.'],
            ['Điểm chung của ba nghiên cứu là các xu hướng trên chủ yếu được xác lập với ảnh tự nhiên.',
             'Lá sầu riêng thì khác, vì dấu hiệu bệnh như vết rầy chích rất nhỏ và dễ mất khi ảnh kém.',
             'Do đó nhóm em kiểm tra lại các xu hướng này trên lá sầu riêng, và so hai hướng khắc phục trong cùng một giao thức.']]))

SLIDES.append(slide(0, 'Câu hỏi nghiên cứu', 'Câu hỏi nghiên cứu',
           '',
           '    <div class="qs" style="font-size:44px;gap:44px 24px;grid-template-columns:190px 1fr">' + ''.join(f'<b>{a}</b><span>{b}</span>' for a, b in qs) + '</div>', '',
           [['Từ khoảng trống vừa nêu, nhóm em đặt ra bốn câu hỏi nghiên cứu.'],
            ['Câu thứ nhất là bước đo: chất lượng ảnh ảnh hưởng đến kết quả phân loại ở mức nào.',
             'Câu thứ hai so sánh hai hướng khắc phục là xử lý ảnh và huấn luyện lại mô hình, xem hướng nào hiệu quả hơn.',
             'Câu thứ ba đi sâu vào hướng xử lý ảnh: chọn kỹ thuật riêng cho từng ảnh có tốt hơn dùng một kỹ thuật cho mọi ảnh hay không.'],
            ['Câu thứ tư kiểm tra lại ba câu trên.',
             'Nhóm em muốn biết các kết luận có còn đúng khi gặp kiểu suy giảm chưa từng thấy, hoặc ảnh đến từ một nguồn khác hay không.']]))

SLIDES.append(slide(1, 'Phương pháp thực hiện', 'Phương pháp thực hiện',
           '',
           quy_trinh(),
           '',
           [['Slide này là toàn bộ quy trình của đồ án, đọc từ trái sang phải.',
             'Các nhãn RQ trên sơ đồ cho biết mỗi câu hỏi được trả lời ở bước nào.'],
            ['Bắt đầu từ bộ DurianLDD, nhóm em gom các ảnh gần trùng lại rồi mới chia thành ba tập train, validation và test, để tránh rò rỉ dữ liệu.',
             'Tiếp theo, nhóm em tạo 42 điều kiện ảnh suy giảm để đo mức ảnh hưởng, ứng với câu hỏi thứ nhất.'],
            ['Từ đây quy trình tách thành hai nhánh.',
             'Ở nhánh trên, mô hình được giữ nguyên, còn bộ chọn xử lý từng ảnh trước khi đưa vào mô hình.',
             'Ở nhánh dưới, mô hình được huấn luyện lại bằng TrivialAugment hoặc augmentation suy giảm.',
             'Cả hai nhánh được đánh giá trên cùng 888 ảnh test để so sánh công bằng.'],
            ['Độ đo chính là macro F1 và độ đo phụ là ECE, nhóm em sẽ giải thích ở phần sau.',
             'Bước cuối cùng kiểm chứng kết quả với kiểu suy giảm chưa thấy và với một nguồn ảnh khác.']]))

SLIDES.append(slide(1, 'Hai hướng tiếp cận', 'Hai hướng tiếp cận: xử lý ảnh và huấn luyện lại mô hình',
           '',
           hai_huong(),
           '',
           [['Slide này nói rõ hơn hai nhánh vừa rồi.',
             'Điểm khác nhau cốt lõi nằm ở chỗ can thiệp vào đâu.'],
            ['Hướng thứ nhất can thiệp vào ảnh.',
             'Ảnh suy giảm được bộ chọn xử lý trước khi phân loại, còn mô hình giữ nguyên trọng số.'],
            ['Hướng thứ hai can thiệp vào mô hình.',
             'Các phép biến đổi được áp dụng lên ảnh huấn luyện để mô hình học lại, nên trọng số thay đổi, như mũi tên vòng trên sơ đồ.',
             'Khi dự đoán, ảnh suy giảm được đưa thẳng vào mô hình mà không qua bước xử lý nào.'],
            ['Hướng thứ hai có hai phương án.',
             'TrivialAugment chọn ngẫu nhiên một phép biến đổi tổng quát cho mỗi ảnh.',
             'Còn augmentation suy giảm dùng đúng 14 kiểu suy giảm của benchmark mà nhóm em sẽ trình bày ở phần sau.']]))

SLIDES.append(slide(2, 'Bộ dữ liệu', 'Bộ dữ liệu',
           '',
           f'''    <img class="fig" src="assets/img/nam_lop.jpg" style="width:1240px" alt="Ảnh mẫu của năm lớp trong DurianLDD">
    <div class="cap">Hình 0. Ảnh mẫu của năm lớp trong DurianLDD</div>
    <div class="two" style="align-items:stretch">
      <div class="box g"><h3>Bộ chính: {link("DurianLDD", DLDD)}</h3><ul><li>4.437 ảnh 224×224, 5 lớp</li><li>Train / val / test: 3.105 / 444 / 888</li><li>Ảnh gần trùng xếp chung một tập</li></ul></div>
      <div class="box"><h3>Bộ kiểm chứng: {link("Mendeley", MEND)}</h3><ul><li>2.474 ảnh, 6 lớp</li><li>Đã loại 121 ảnh gần trùng với bộ chính</li></ul></div>
    </div>''',
           '',
           [['Tiếp theo là dữ liệu.',
             'Bộ chính là DurianLDD, gồm 4.437 ảnh kích thước 224×224 thuộc năm lớp như hình phía trên.',
             'Lớp ít nhất là đốm tảo với 733 ảnh, lớp nhiều nhất là lá khỏe với 976 ảnh, nên năm lớp khá cân bằng.',
             'Nhãn do chuyên gia nông nghiệp gán.'],
            ['Khi kiểm tra cách chia gốc, nhóm em phát hiện 3 cặp ảnh gần như giống hệt nhau, trong đó một ảnh nằm ở train còn ảnh kia nằm ở test.',
             'Nếu giữ nguyên thì mô hình sẽ được kiểm tra trên ảnh nó gần như đã thấy, tức là bị rò rỉ dữ liệu.',
             'Vì vậy nhóm em tìm các cặp này bằng mã băm dHash, gom ảnh gần trùng thành cụm và xếp cả cụm vào cùng một tập.',
             'Kết quả là 3.105 ảnh train, 444 ảnh validation và 888 ảnh test.',
             'Hạn chế còn lại là dữ liệu không có mã cây, nên ảnh của cùng một cây vẫn có thể nằm ở hai tập.'],
            ['Về tiền xử lý, ảnh được chuẩn hóa theo trung bình và độ lệch chuẩn của ImageNet, vì các mô hình đã được huấn luyện sẵn trên ImageNet.',
             'Ảnh train được lật và xoay tối đa 15 độ.'],
            ['Bộ thứ hai là Mendeley, chụp tại Bình Phước và Tiền Giang.',
             'Ảnh được chụp cận một lá và cắt bớt nền về 400 × 400.',
             'Sau khi loại 121 ảnh gần trùng với bộ chính, bộ này còn 2.474 ảnh và chỉ được dùng để kiểm chứng.']]))

fam = [('s_sach', '<b>Ảnh gốc</b>'), ('s_brightness_dark', 'Tối'), ('s_brightness_bright', 'Quá sáng'), ('s_lowlight', 'Thiếu sáng'), ('s_contrast_low', 'Tương phản thấp'),
       ('s_contrast_high', 'Tương phản cao'), ('s_blur', 'Mờ'), ('s_motion_blur', 'Mờ chuyển động'), ('s_lowres', 'Phân giải thấp'), ('s_noise', 'Nhiễu'),
       ('s_sensor_noise', 'Nhiễu cảm biến'), ('s_jpeg', 'Nén JPEG'), ('s_glare', 'Chói'), ('s_shadow', 'Bóng đổ'), ('s_color_cast', 'Lệch màu')]
SLIDES.append(slide(3, 'Benchmark 14 × 3', 'Benchmark: 14 kiểu suy giảm × 3 mức',
           'Ảnh sạch được biến đổi bằng phép mô phỏng có kiểm soát: <b>14 kiểu × 3 mức = 42 điều kiện</b>.',
           tiles(fam, 8, 'white-space:nowrap;gap:10px;width:100%'),
           f'Thêm <b>4 kiểu</b> từ {link("ImageNet-C", INC)}: độ sáng, nhiễu xung, mờ chuyển động và tuyết. Chỉ dùng để kiểm tra, <b>không dùng khi huấn luyện</b> (RQ4).',
           [['Để đo riêng ảnh hưởng của chất lượng ảnh, nhóm em tạo ảnh suy giảm từ chính ảnh gốc theo 14 kiểu như trên slide.',
             'Mỗi kiểu có ba mức nhẹ, vừa và nặng, tổng cộng là 42 điều kiện.'],
            ['Vì lá và nhãn bệnh được giữ nguyên, phần chênh lệch macro F1 giữa ảnh gốc và ảnh suy giảm có thể quy cho chính phép biến đổi.',
             'Các mức được chọn trên tập validation và cố định trước khi đánh giá trên tập test.',
             'Hạn chế của cách làm này là ảnh suy giảm được mô phỏng, nên chưa chắc phản ánh đúng ảnh kém chất lượng ngoài thực địa.'],
            ['Ngoài 14 kiểu trên, nhóm em giữ riêng 4 kiểu từ ImageNet-C là độ sáng, nhiễu xung, mờ chuyển động và tuyết.',
             'Bốn kiểu này không được dùng khi huấn luyện, mà chỉ dùng để trả lời câu hỏi thứ tư.']]))

def frac(top, bottom):
    """Phân số viết trên dưới: tử số trên, mẫu số dưới."""
    return f'<span class="fr"><span>{top}</span><span>{bottom}</span></span>'


SLIDES.append(slide(3, 'Độ đo đánh giá', 'Độ đo đánh giá',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 1fr;gap:40px;align-items:stretch">
      <div class="box"><h3>Macro F1: độ chính xác theo từng lớp bệnh</h3>
        <div class="fm">F1<sub>c</sub> = ''' + frac('2 · P<sub>c</sub> · R<sub>c</sub>', 'P<sub>c</sub> + R<sub>c</sub>') + '''<br>Macro F1 = ''' + frac('F1<sub>1</sub> + F1<sub>2</sub> + … + F1<sub>5</sub>', '5') + '''</div>
        <div class="sub">Trong đó</div>
        <ul><li><b>P<sub>c</sub></b> (precision): tỉ lệ đoán đúng lớp c</li><li><b>R<sub>c</sub></b> (recall): tỉ lệ ảnh lớp c được nhận ra</li><li><b>Ví dụ</b>: F1 = 0,97; 0,95; 0,98; 0,96; 0,94 → 0,96</li></ul></div>
      <div class="box"><h3>ECE: độ tin cậy có sát thực tế không</h3>
        <div class="fm">ECE = Σ<sub>b</sub> ''' + frac('n<sub>b</sub>', 'N') + ''' × | tỉ lệ đúng<sub>b</sub> − độ tin cậy<sub>b</sub> |</div>
        <div class="sub">Trong đó</div>
        <ul><li><b>b</b>: một trong <b>15 nhóm</b> ảnh chia theo độ tin cậy cao nhất của mô hình</li><li><b>n<sub>b</sub></b>: số ảnh của nhóm b; <b>N</b>: tổng số ảnh</li><li><b>Ví dụ</b>: 100 ảnh tin 90%, đúng 80 ảnh → lệch |0,80 − 0,90| = <b class="r">0,10</b></li></ul></div>
    </div>''',
           ['<b>Macro F1</b> (độ đo chính) càng gần 1 càng tốt; <b>ECE</b> càng gần 0 càng tốt',
            'Bổ trợ: ma trận nhầm lẫn; so sánh hai phương pháp bằng <b>bootstrap 95%</b> và <b>McNemar + Holm</b>'],
           [['Trước khi vào kết quả, em giới thiệu hai độ đo được sử dụng.'],
            ['Độ đo chính là macro F1, ở ô bên trái.',
             'F1 của một lớp là trung bình điều hòa của precision và recall.',
             'Precision là tỉ lệ dự đoán đúng trong số ảnh được đoán là lớp đó, còn recall là tỉ lệ ảnh thật của lớp đó được nhận ra.',
             'Macro F1 lấy trung bình F1 của năm lớp với trọng số bằng nhau, nên lớp ít ảnh không bị lớp nhiều ảnh lấn át.',
             'Đó là lý do nhóm em dùng macro F1 thay cho accuracy.'],
            ['Độ đo phụ là ECE, ở ô bên phải, cho biết độ tin cậy mà mô hình báo có khớp với tỉ lệ đúng thực tế hay không.',
             'Nhóm em chia ảnh thành 15 khoảng theo độ tin cậy cao nhất, tính độ lệch giữa tỉ lệ đúng và độ tin cậy trung bình trong từng khoảng, rồi lấy trung bình có trọng số theo số ảnh.',
             'Chẳng hạn 100 ảnh được mô hình tin 90% nhưng chỉ đúng 80 ảnh thì khoảng đó lệch 0,10.',
             'ECE càng gần 0 thì độ tin cậy càng đáng tin, nhưng nó chỉ đo mức hiệu chỉnh chứ không thay cho độ chính xác.'],
            ['Bên cạnh hai độ đo này, nhóm em dùng ma trận nhầm lẫn để xem mô hình hay nhầm giữa những lớp nào.',
             'Khi so sánh hai phương pháp, nhóm em báo khoảng tin cậy bootstrap 95% của chênh lệch macro F1 và dùng kiểm định McNemar có hiệu chỉnh Holm.',
             'Một chênh lệch chỉ được xem là đủ căn cứ khi khoảng tin cậy không chứa 0.']]))

SLIDES.append(slide(3, 'Cấu hình huấn luyện', 'Cấu hình huấn luyện',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 1fr;gap:40px;align-items:stretch">
      <div class="box"><h3>Thiết lập huấn luyện</h3><ul>
        <li>Hàm mất mát: <b>Cross-Entropy</b></li>
        <li>Bộ tối ưu: <b>AdamW</b><ul><li>Tốc độ học 2e-4</li><li>Lịch giảm tốc độ học: cosine</li><li>Weight decay 0,01</li></ul></li>
        <li>Batch size: 32</li>
        <li>Số epoch: tối đa <b>30</b><ul><li>Dừng sớm sau 7 epoch không cải thiện</li><li>Giữ epoch có macro F1 validation cao nhất</li></ul></li>
        <li>Môi trường: PyTorch, timm, GPU Tesla T4</li></ul></div>
      <div class="box g"><h3>Tiêu chí kết luận một cải thiện</h3><ul>
        <li><b>Khoảng tin cậy bootstrap 95%</b><ul><li>Lấy mẫu lại theo ảnh</li><li>Khoảng không chứa 0 → đủ căn cứ</li></ul></li>
        <li>Kiểm định <b>McNemar</b><ul><li>Dùng khi so sánh trên cùng mô hình</li><li>Hiệu chỉnh Holm cho nhiều phép so sánh</li></ul></li>
        <li>Huấn luyện lại: <b>3 seed</b><ul><li>Chênh lệch phải vượt 2,5 lần độ lệch chuẩn giữa các seed</li></ul></li></ul></div>
    </div>''',
           'Mức ảnh suy giảm và ngưỡng của bộ chọn đều <b>được cố định trước khi mở tập test</b>.',
           [['Slide này gồm hai phần: thiết lập huấn luyện ở bên trái và tiêu chí kết luận ở bên phải.'],
            ['Về thiết lập, các mô hình dùng hàm mất mát Cross-Entropy và bộ tối ưu AdamW với weight decay 0,01.',
             'Batch size là 32, tốc độ học 2e-4 giảm dần theo lịch cosine.',
             'Mô hình được huấn luyện tối đa 30 epoch, dừng sớm nếu 7 epoch liền không cải thiện, và giữ lại epoch có macro F1 trên validation cao nhất.',
             'Riêng ba mô hình huấn luyện lại thì chạy đủ 30 epoch, và epoch được chọn dựa trên cả ảnh sạch lẫn ảnh suy giảm mức 2 của validation.'],
            ['Ô bên phải là cách nhóm em quyết định một phương pháp có thật sự tốt hơn hay không.',
             'Một chênh lệch nhỏ có thể chỉ do ngẫu nhiên, nên mỗi mức tăng đều đi kèm khoảng tin cậy 95% tính bằng bootstrap theo ảnh.',
             'Khi so sánh trên cùng một mô hình, nhóm em dùng thêm kiểm định McNemar có hiệu chỉnh Holm.',
             'Với các mô hình huấn luyện lại, mỗi cách được chạy 3 lần với 3 seed khác nhau, và một chênh lệch chỉ được xem là đủ căn cứ khi lớn hơn 2,5 lần độ lệch chuẩn giữa các lần chạy.'],
            ['Cuối cùng, mức ảnh suy giảm và ngưỡng của bộ chọn đều được cố định trước khi mở tập test.']]))

SLIDES.append(slide(3, 'TN1 Baseline Model', 'Thực nghiệm 1. Baseline Model',
           '',
           '''    <div class="two" style="grid-template-columns:930px 1fr;gap:30px;align-items:center">
      <table class="kt"><tr><th>Mô hình</th><th>Kiến trúc</th><th>Tham số</th><th>F1 val</th></tr>
      <tr><td>HOG + SVM</td><td>truyền thống</td><td>—</td><td>0,400</td></tr>
      <tr><td>MobileNetV3-S</td><td>CNN nhẹ</td><td>1,52 tr</td><td>0,929</td></tr>
      <tr><td>ResNet-50</td><td>CNN cổ điển</td><td>23,52 tr</td><td>0,972</td></tr>
      <tr><td>ConvNeXt-Tiny</td><td>CNN hiện đại</td><td>27,82 tr</td><td>0,978</td></tr>
      <tr class="hot"><td>''' + link('Swin-Tiny', SWIN) + '''</td><td>Transformer</td><td>27,52 tr</td><td>0,966</td></tr></table>
      <div><img class="fig" src="assets/hinh/chon_baseline.png" style="width:879px;max-width:100%;padding:6px" alt="F1 ảnh sạch và mức giảm F1 của ba mô hình, trung bình 3 seed"><div class="cap">Hình 0. Macro F1 ảnh sạch và mức giảm khi ảnh suy giảm (validation, trung bình ± độ lệch chuẩn qua 3 seed)</div></div>
    </div>''',
           ['F1 ảnh sạch của ba mạng sâu chênh <b>không quá 0,01</b>, nên xét thêm mức giảm khi ảnh suy giảm',
            '<b>Swin-Tiny</b> giảm ít nhất (0,136, so với 0,219 và 0,260) nên được chọn'],
           [['Thực nghiệm đầu tiên là chọn mô hình tham chiếu, làm nền cho mọi so sánh phía sau.',
             'Nhóm em thử năm mô hình đại diện cho năm nhóm kiến trúc, từ phương pháp truyền thống HOG kết hợp SVM cho đến Transformer là Swin-Tiny.'],
            ['Bảng bên trái là macro F1 trên 444 ảnh validation.',
             'HOG kết hợp SVM và MobileNetV3-Small thấp hơn hẳn nên nhóm em không xét tiếp.',
             'Ba mạng còn lại chênh nhau không quá 0,01 trên ảnh sạch, nên theo quy tắc đặt trước, nhóm em chọn mô hình giảm ít nhất khi ảnh suy giảm.'],
            ['Hình bên phải là mức giảm trung bình qua 3 lần chạy trên 5 kiểu suy giảm.',
             'Swin-Tiny giảm 0,136, ít hơn ConvNeXt-Tiny với 0,219 và ResNet-50 với 0,260.',
             'Vì vậy Swin-Tiny được chọn làm mô hình tham chiếu cho mọi thực nghiệm sau.'],
            ['<i>Nếu thầy hỏi kết quả trên tập test:</i> trên ảnh sạch của test, ba mạng lớn đạt 0,962 đến 0,964, MobileNetV3-Small đạt 0,937 và HOG kết hợp SVM đạt 0,407.']]))

SLIDES.append(slide(3, 'TN2 Độ nhạy', 'Thực nghiệm 2. Độ nhạy với ảnh suy giảm',
           '',
           '''    <div class="two" style="grid-template-columns:960px 1fr;gap:50px;align-items:center">
      <div><img class="fig" src="assets/hinh/do_nhay.png" style="width:1011px;max-width:100%;padding:8px" alt="Bản đồ nhiệt mức giảm macro F1 theo kiểu và mức ảnh suy giảm"><div class="cap">Hình 2. Mức giảm macro F1 so với ảnh sạch theo kiểu và mức ảnh suy giảm (test)</div></div>
      <div class="col"><ul><li>Macro F1: ảnh sạch <b>0,962</b> → trung bình 42 điều kiện <b class="r">0,869</b></li><li><b>34/42</b> điều kiện giảm có ý nghĩa thống kê</li><li>Nặng nhất ở mức 3: <b class="r">nén JPEG</b> (0,375), <b class="r">mờ</b> (0,304)</li><li>Lá bị rầy chịu ảnh hưởng lớn nhất: recall còn <b class="r">9%</b> khi ảnh mờ nặng</li></ul></div>
    </div>''',
           '',
           [['Có mô hình tham chiếu rồi, thực nghiệm 2 trả lời câu hỏi thứ nhất: ảnh suy giảm làm mô hình giảm bao nhiêu.',
             'Mỗi ô trên bản đồ nhiệt là mức giảm macro F1 so với ảnh sạch, theo từng kiểu và từng mức suy giảm trên tập test.'],
            ['Nhìn tổng thể, macro F1 giảm từ 0,962 trên ảnh sạch xuống trung bình 0,869.',
             '34 trên 42 điều kiện giảm có ý nghĩa thống kê theo kiểm định McNemar có hiệu chỉnh Holm.'],
            ['Mức giảm tăng dần theo mức suy giảm.',
             'Ở mức 1, hầu hết các kiểu chỉ giảm dưới 0,06, ngoại trừ độ phân giải thấp với 0,100.',
             'Đến mức 3 thì nén JPEG giảm 0,375 và mờ giảm 0,304, là hai kiểu nặng nhất, trong khi tương phản thấp chỉ giảm 0,011.',
             'Thứ tự này phụ thuộc vào cách nhóm em chọn mức cho từng kiểu, nên không nên đọc như một thứ hạng tuyệt đối.'],
            ['Xét theo lớp, lá bị rầy chịu ảnh hưởng nặng nhất.',
             'Khi ảnh mờ nặng, tỉ lệ nhận đúng lớp này chỉ còn 9%, phần lớn bị đoán thành đốm Phomopsis.',
             'Một cách giải thích là vết chích nhỏ bị xóa khi ảnh mờ, nhưng nhóm em chưa kiểm chứng trực tiếp điều này.']]))

SLIDES.append(slide(3, 'TN3 Một kỹ thuật cố định', 'Thực nghiệm 3. Một kỹ thuật xử lý cho mọi ảnh',
           ['Áp dụng một kỹ thuật cho mọi ảnh: tốt nhất là gamma, chỉ tăng <b>+0,001</b>',
            'Unsharp mask mạnh làm macro F1 trung bình <b class="r">giảm 0,120</b>'],
           '''    <table class="kt" style="font-size:33px"><tr><th>Kỹ thuật</th><th>Kiểu ảnh suy giảm</th><th>Mức tăng F1</th><th>Khoảng tin cậy 95%</th></tr>
      <tr class="hot"><td>Unsharp mask</td><td>Độ phân giải thấp</td><td><b>+0,089</b></td><td>0,073 đến 0,106</td></tr>
      <tr><td>Unsharp mask</td><td>Mờ chuyển động</td><td>+0,056</td><td>0,045 đến 0,068</td></tr>
      <tr><td>Unsharp mask</td><td>Mờ</td><td>+0,038</td><td>0,027 đến 0,049</td></tr>
      <tr><td>Lọc song phương</td><td>Nhiễu cảm biến</td><td>+0,038</td><td>0,027 đến 0,048</td></tr>
      <tr><td>Lọc song phương</td><td>Nhiễu</td><td>+0,030</td><td>0,021 đến 0,039</td></tr></table>
    <div class="gray" style="margin-top:4px"><b>Unsharp mask</b>: ảnh + a·(ảnh − ảnh làm mờ Gauss) → làm rõ cạnh. <b>Lọc song phương</b>: làm mịn nhưng giữ cạnh.</div>''',
           ['Một kỹ thuật <b>có ích với kiểu này nhưng gây hại với kiểu khác</b>: unsharp mask mạnh làm F1 ảnh nhiễu giảm <b class="r">0,38</b>',
            'Do đó cần <b>chọn cách xử lý theo từng ảnh</b>'],
           [['Đã thấy mô hình giảm, câu hỏi tiếp theo là làm sao bù lại.',
             'Cách đơn giản nhất là áp dụng cùng một kỹ thuật xử lý cho mọi ảnh.',
             'Tuy nhiên khi tính trung bình trên mọi điều kiện, không kỹ thuật nào hơn rõ rệt so với giữ nguyên ảnh.',
             'Kỹ thuật tốt nhất là chỉnh gamma cũng chỉ tăng 0,001, còn unsharp mask mạnh thậm chí làm macro F1 giảm 0,120.'],
            ['Trước khi đi tiếp, em giải thích nhanh hai kỹ thuật ở dòng chú thích dưới bảng.',
             'Unsharp mask là phép làm nét: lấy ảnh trừ đi bản làm mờ Gauss của nó để được phần cạnh và chi tiết, rồi cộng phần này trở lại ảnh với hệ số a.',
             'Nhờ vậy cạnh rõ hơn, nhưng nhiễu cũng bị khuếch đại theo.',
             'Còn lọc song phương làm mịn ảnh nhưng chỉ lấy trung bình các điểm có màu gần nhau, nên vẫn giữ được cạnh.'],
            ['Nếu chỉ xét 33 cặp kỹ thuật và kiểu suy giảm hợp với nhau về nguyên lý, có 5 cặp được xác nhận là có lợi như trong bảng.',
             'Lớn nhất là unsharp mask với ảnh độ phân giải thấp, tăng 0,089.'],
            ['Vấn đề là một kỹ thuật có thể giúp ảnh này nhưng lại hại ảnh khác.',
             'Unsharp mask mạnh giúp ảnh mờ, nhưng làm macro F1 trên ảnh nhiễu giảm 0,38 vì khuếch đại cả nhiễu, và làm ảnh sạch giảm 0,075.',
             'Đây chính là lý do nhóm em xây dựng bộ chọn để quyết định cách xử lý cho từng ảnh.',
             'Bộ chọn sẽ được trình bày ở thực nghiệm 5, ngay sau phần huấn luyện lại.']]))

SLIDES.append(slide(3, 'TN4 Huấn luyện lại', 'Thực nghiệm 4. Huấn luyện lại với augmentation suy giảm',
           '',
           '''    <div class="two" style="grid-template-columns:1200px 1fr;gap:40px;align-items:center">
      <div><img class="fig" src="assets/hinh/theo_muc.png" style="width:1260px;max-width:100%;padding:8px" alt="Macro F1 theo mức ảnh suy giảm của bốn phương pháp thống"><div class="cap">Hình 5. Macro F1 theo mức ảnh suy giảm, trung bình 14 kiểu (test)</div></div>
      <div class="col"><div class="sub">Cách làm</div><ul><li>50% ảnh train bị làm suy giảm theo 14 kiểu</li><li>3 seed</li></ul><div class="sub">Kết quả</div><ul><li>Trung bình 42 điều kiện: <b class="r">+0,070</b></li><li>Mức 3: <b>0,950</b> so với 0,782 khi không xử lý</li></ul></div>
    </div>''',
           '',
           [['Chuyển sang hướng thứ hai, thực nghiệm 4 huấn luyện lại Swin-Tiny với ảnh suy giảm.',
             'Mỗi ảnh train có 50% khả năng bị làm suy giảm theo một trong 14 kiểu, với mức dao động ngẫu nhiên 10% quanh ba mức.',
             'Cấu hình huấn luyện giữ nguyên như mô hình baseline, chỉ khác ở phần augmentation, và mô hình được chạy 3 lần.'],
            ['Hình bên trái cho thấy macro F1 của từng phương pháp khi mức suy giảm tăng dần từ ảnh sạch đến mức 3, lấy trung bình trên 14 kiểu đã thấy.',
             'Trên ảnh sạch, bốn phương pháp gần như bằng nhau.',
             'Nhưng khi ảnh suy giảm nặng dần, để nguyên ảnh giảm nhanh nhất và chỉ còn 0,782 ở mức 3.',
             'Bộ chọn còn 0,805 và TrivialAugment còn 0,896, trong khi augmentation suy giảm vẫn giữ được 0,950.'],
            ['Tính trung bình trên 42 điều kiện, huấn luyện lại với ảnh suy giảm tăng macro F1 từ 0,898 lên 0,968, tức 0,070.',
             'Đây là mức tăng lớn nhất trong các phương pháp.'],
            ['<i>Nếu thầy hỏi vì sao khác con số 0,096 nhóm em báo cáo trước đây:</i> con số đó được tính giữa hai mô hình khác cấu hình và chỉ chạy một lần.',
             'Khi so trong cùng cấu hình với 3 seed, mức tăng là 0,070.']]))

def dong(ten, f1, chenh, hot=''):
    return f'      <tr{hot}><td>{ten}</td><td>{f1}</td><td>{chenh}</td></tr>\n'


SLIDES.append(slide(3, 'TN5 Bộ chọn', 'Thực nghiệm 5. Bộ chọn xử lý ảnh theo từng ảnh',
           '',
           '''    <div class="two" style="grid-template-columns:1000px 1fr;gap:24px;align-items:center">
      <div><img class="fig" src="assets/hinh/luat_bo_chon_gk.png" style="width:994px;max-width:100%;padding:6px" alt="Vùng áp dụng của hai luật của bộ chọn">
      <div class="cap">Hình 0. Quy ước xử lý ảnh của bộ chọn</div></div>
      <div><table class="kt"><tr><th>Ablation (validation)</th><th>Macro F1</th><th>So với đầy đủ</th></tr>
''' + dong('Không xử lý', '0,861', '−0,020') + dong('<b>Bộ chọn đầy đủ</b>', '<b>0,880</b>', '—', ' class="hot"')
           + dong('Bỏ luật mờ', '0,866', '<b class="r">−0,014</b>') + dong('Bỏ luật nhiễu', '0,875', '−0,005') + dong('Bỏ điều kiện chặn', '0,875', '−0,005')
           + dong('Luôn làm nét mạnh', '0,747', '−0,133') + dong('Oracle theo kiểu suy giảm', '0,886', '+0,006') + '''    </table>
      <div class="note">Oracle: biết trước kiểu suy giảm, không áp dụng được</div></div>
    </div>''',
           ['Luật nhiễu được xét trước vì <b>làm nét ảnh nhiễu sẽ khuếch đại nhiễu</b>; <b>luật mờ</b> đóng góp nhiều nhất',
            'Trên test: <b>+0,017</b> (KTC 95%: 0,014 đến 0,020), tối đa 7 ms mỗi ảnh; chỉ kém oracle 0,006'],
           [['Quay lại hướng xử lý ảnh, thực nghiệm 5 là bộ chọn, xuất phát từ nhận xét ở thực nghiệm 3 rằng mỗi ảnh cần một cách xử lý riêng.',
             'Bộ chọn là một tập luật ngưỡng chứ không phải mô hình học sâu.',
             'Với mỗi ảnh, bộ chọn đo ba đặc trưng: mức nhiễu theo phương pháp Immerkær, độ sáng trung bình, và phương sai của hệ số MSCN.',
             'MSCN là một thống kê nền của thuật toán BRISQUE, và phương sai của nó giảm xuống khi ảnh bị mờ.',
             'Ảnh sau khi xử lý được đưa vào Swin-Tiny mà không cần huấn luyện lại.'],
            ['Hình bên trái mô tả hai luật.',
             'Luật 1 ở ô trái: nếu mức nhiễu từ 0,0106 trở lên thì lọc song phương 7×7, trừ khi độ sáng trung bình dưới 0,308, vì vùng tối dễ bị nhầm là nhiễu.',
             'Luật 2 ở ô phải: nếu phương sai MSCN không quá 0,18 thì làm nét bằng unsharp mask với sigma 1,0 và amount 3,0, trừ khi mức nhiễu lớn hơn 0,0034.',
             'Các trường hợp còn lại được giữ nguyên.',
             'Luật nhiễu được xét trước vì làm nét ảnh nhiễu gây hại rất nặng, như đã thấy ở thực nghiệm 3.'],
            ['Bốn ngưỡng được chọn trên validation sao cho macro F1 trung bình trên 42 điều kiện cao nhất, với ràng buộc macro F1 trên ảnh sạch giảm không quá 0,005.',
             'Sau đó các ngưỡng được khóa lại trước khi mở tập test.'],
            ['Bảng bên phải là ablation trên validation, tức nhóm em bỏ lần lượt từng thành phần rồi đo lại.',
             'Bộ chọn đầy đủ đạt 0,880, cao hơn để nguyên ảnh 0,020.',
             'Bỏ luật mờ làm macro F1 giảm 0,014 nên đây là thành phần quan trọng nhất, còn bỏ luật nhiễu hay bỏ điều kiện chặn đều giảm khoảng 0,005.',
             'Nếu luôn làm nét mạnh cho mọi ảnh thì macro F1 giảm tới 0,133, cho thấy việc chọn theo từng ảnh là cần thiết.',
             'Còn oracle, tức biết trước kiểu suy giảm, cũng chỉ cao hơn bộ chọn 0,006.'],
            ['Trên tập test, bộ chọn tăng macro F1 từ 0,869 lên 0,886, tức 0,017 với khoảng tin cậy 95% từ 0,014 đến 0,020, mà không làm giảm kết quả trên ảnh sạch.',
             'Về tốc độ, bộ chọn mất tối đa khoảng 7 mili giây cho mỗi ảnh.'],
            ['Mức tăng này có ý nghĩa thống kê nhưng còn nhỏ.',
             'Các điều kiện chặn cũng chưa ngăn được mọi trường hợp: ở mức 3 của tương phản thấp và bóng đổ, ảnh vẫn bị nhận nhầm là ảnh mờ nên macro F1 giảm khoảng 0,030.']]))

SLIDES.append(slide(3, 'TN6 Kiểu suy giảm chưa thấy', 'Thực nghiệm 6. Kiểu suy giảm chưa thấy',
           '',
           '''    <div class="two" style="grid-template-columns:740px 1fr;gap:30px;align-items:start">
      <div class="col"><ul>
        <li><b>Mục tiêu</b>: đo trên kiểu suy giảm <b>chưa thấy</b></li>
        <li>29 kiểu từ ImageNet-C và ImageNet-C-bar<ul><li>Khớp độ khó → còn 9 kiểu</li></ul></li>
        <li><b>MSD</b>: khoảng cách tới dữ liệu huấn luyện<ul><li>Ngưỡng gần/xa: <b>3,14</b></li></ul></li>
        <li><b>4 kiểu dành riêng cho test</b></li></ul>
  ''' + tiles([('u_brightness', 'Độ sáng'), ('u_impulse', 'Nhiễu xung'), ('u_motion', 'Mờ chuyển động'), ('u_snow', 'Tuyết')], 4, 'white-space:nowrap;gap:8px;width:740px;margin-top:10px') + '''</div>
      <table class="kt" ><tr><th></th><th>Độ sáng</th><th>Nhiễu xung</th><th>Mờ chuyển động</th><th>Tuyết</th><th>TB</th></tr>
      <tr><td><b>MSD</b></td><td>2,67</td><td>1,40</td><td>1,29</td><td class="r"><b>3,77</b></td><td>—</td></tr>
      <tr><td>Không xử lý</td><td>0,820</td><td>0,928</td><td>0,866</td><td>0,789</td><td>0,850</td></tr>
      <tr><td>Bộ chọn</td><td>0,820</td><td class="r">0,918</td><td><b>0,912</b></td><td>0,796</td><td>0,861</td></tr>
      <tr><td>Baseline</td><td>0,919</td><td>0,952</td><td>0,896</td><td>0,822</td><td>0,897</td></tr>
      <tr><td>TrivialAugment</td><td>0,964</td><td>0,964</td><td>0,959</td><td>0,820</td><td><b>0,927</b></td></tr>
      <tr><td>Suy giảm</td><td>0,960</td><td>0,966</td><td>0,975</td><td class="r">0,783</td><td>0,921</td></tr></table>
    </div>''',
           ['Bộ chọn chỉ có lợi rõ ở <b>mờ chuyển động</b> (+0,046), kém hơn ở nhiễu xung (−0,010)',
            'So với baseline huấn luyện lại: TrivialAugment <b>+0,030</b> (đủ căn cứ), augmentation suy giảm +0,024 (chưa đủ)',
            '<b>Tuyết</b> là kiểu khác xa nhất so với dữ liệu huấn luyện (MSD 3,77) nên khó nhất'],
           [['Đến đây, các kết quả đều đo trên 14 kiểu đã dùng khi huấn luyện và khi chọn ngưỡng cho bộ chọn.',
             'Thực nghiệm 6 trả lời phần đầu của câu hỏi thứ tư: với những kiểu suy giảm chưa từng gặp, các phương pháp còn hiệu quả không.'],
            ['Nhóm em xuất phát từ 29 kiểu ứng viên trong ImageNet-C và ImageNet-C-bar.',
             'Với mỗi kiểu, nhóm em chọn 3 mức sao cho ConvNeXt-Tiny giảm macro F1 xấp xỉ ba mức của 14 kiểu đã thấy, và sau bước này còn 9 kiểu đạt yêu cầu.',
             'Trong đó 4 kiểu được dành riêng cho tập test, và việc chia này được làm trước khi chạy.'],
            ['Để biết một kiểu gần hay xa dữ liệu huấn luyện, nhóm em dùng khoảng cách MSD, tức Minimal Sample Distance, được đề xuất trong nghiên cứu “On Interaction Between Augmentations and Corruptions in Natural Corruption Robustness” năm 2021.',
             'Mỗi phép biến đổi làm đặc trưng ở lớp cuối của Swin-Tiny dịch đi một đoạn.',
             'MSD là khoảng cách nhỏ nhất giữa dịch chuyển do kiểu suy giảm gây ra với dịch chuyển do các mẫu augmentation suy giảm gây ra.',
             'MSD càng nhỏ thì kiểu đó càng giống dữ liệu huấn luyện.',
             'Ngưỡng phân biệt gần và xa là 3,14, bằng MSD lớn nhất của chính 14 kiểu đã thấy khi bỏ lần lượt từng kiểu ra.',
             'Theo ngưỡng này, mờ chuyển động với 1,29 và nhiễu xung với 1,40 là kiểu gần, tuyết với 3,77 là kiểu xa, còn độ sáng với 2,67 thì chưa rõ vì khoảng tin cậy chứa ngưỡng.'],
            ['Bảng bên phải là macro F1 trên tập test, lấy trung bình ba mức.',
             'Khi không xử lý, trung bình còn 0,850.',
             'Bộ chọn chỉ có lợi rõ ở mờ chuyển động, tăng 0,046, vì kiểu này gần với ảnh mờ mà luật làm nét nhắm tới, nhưng lại giảm 0,010 ở nhiễu xung.'],
            ['Với hướng huấn luyện lại, so với baseline đạt 0,897, TrivialAugment tăng 0,030 và đủ căn cứ, còn augmentation suy giảm tăng 0,024 nhưng chưa vượt ngưỡng.',
             'Nguyên nhân chủ yếu nằm ở tuyết, nơi macro F1 giảm từ 0,822 xuống 0,783.',
             'Tuyết vốn được chọn có chủ đích làm kiểu xa nhất để thử giới hạn tổng quát hóa.',
             'Nếu bỏ tuyết thì mức tăng lần lượt là 0,040 và 0,045, nhưng đây là phân tích sau khi đã có kết quả nên chỉ để tham khảo.']]))

SLIDES.append(slide(3, 'TN7 TrivialAugment', 'Thực nghiệm 7. Augmentation tổng quát (TrivialAugment)',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 780px;gap:32px;align-items:start">
      <div class="col"><ul>
        <li><b>Câu hỏi</b>: mức tăng sau huấn luyện lại đến từ việc thấy nhiều biến đổi nói chung, hay từ việc học đúng 14 kiểu suy giảm?</li>
        <li><b>Cách làm</b>: cùng Swin-Tiny, 30 epoch, 3 seed, đo trên test<ul><li><b>Baseline</b>: lật và xoay thông thường</li><li><b>TrivialAugment</b>: mỗi ảnh một phép ngẫu nhiên, gồm cả đổi sáng, màu, tương phản</li><li><b>Augmentation suy giảm</b>: mô phỏng đúng 14 kiểu của benchmark</li><li><b>TrivialAugment hình học</b>: chỉ giữ phép biến đổi hình học, bỏ phép đổi sáng, màu (1 seed)</li></ul></li>
        <li><b>Phát hiện</b><ul><li>TrivialAugment đóng góp <b>64%</b> mức tăng: +0,045 trên +0,070</li><li>Học đúng kiểu thêm <b>+0,025</b> trên kiểu đã thấy, nhưng trên kiểu chưa thấy hai cách <b>chưa phân biệt được</b></li><li>TrivialAugment hình học <b>không hơn baseline</b> (−0,014)</li></ul></li></ul></div>
      <div><table class="kt"><tr><th>Macro F1 (test)</th><th>Kiểu đã thấy</th><th>Kiểu chưa thấy</th></tr>
      <tr><td>Baseline</td><td>0,898</td><td>0,897</td></tr>
      <tr><td>TrivialAugment</td><td>0,943</td><td><b>0,927</b></td></tr>
      <tr><td>Augmentation suy giảm</td><td><b>0,968</b></td><td>0,921</td></tr>
      <tr><td>TrivialAugment hình học *</td><td>0,884</td><td>0,866</td></tr></table>
      <div class="note">* 1 seed. Kiểu đã thấy: 14 kiểu, 42 điều kiện. Kiểu chưa thấy: 4 kiểu của TN6</div></div>
    </div>''',
           ['Lợi ích của TrivialAugment <b>không đến từ augmentation nói chung</b>: bỏ phép đổi sáng, màu thì mất',
            'Học đúng kiểu suy giảm chỉ thêm lợi thế trên <b>kiểu đã gặp</b>'],
           [['Thực nghiệm 6 để lại một điểm đáng chú ý: TrivialAugment, một augmentation tổng quát, lại tốt ngang augmentation suy giảm trên kiểu chưa thấy.',
             'Vì vậy thực nghiệm 7 đặt câu hỏi: mức tăng sau huấn luyện lại đến từ việc mô hình thấy nhiều biến đổi nói chung, hay từ việc học đúng các kiểu suy giảm của benchmark?'],
            ['Để trả lời, nhóm em huấn luyện bốn cách trên cùng Swin-Tiny với cùng cấu hình, đủ 30 epoch và cùng quy tắc chọn checkpoint.',
             'Baseline chỉ lật và xoay thông thường.',
             'TrivialAugment chọn ngẫu nhiên một phép biến đổi cho mỗi ảnh, gồm cả phép hình học như xoay, cắt xiên, dịch lẫn phép đổi sáng, màu và tương phản.',
             'Augmentation suy giảm mô phỏng đúng 14 kiểu của benchmark.',
             'Ba cách này đều chạy 3 seed.',
             'Cách thứ tư là TrivialAugment hình học, chỉ giữ các phép Identity, ShearX, ShearY, TranslateX, TranslateY và Rotate, và mới chạy 1 seed.'],
            ['Từ bảng bên phải, nhóm em có ba phát hiện.',
             'Thứ nhất, TrivialAugment đóng góp phần lớn mức tăng.',
             'Trên 14 kiểu đã thấy, baseline đạt 0,898, TrivialAugment đạt 0,943 và augmentation suy giảm đạt 0,968.',
             'Như vậy TrivialAugment tăng 0,045 trên tổng mức tăng 0,070, tức khoảng 64%, và phần 0,025 còn lại nhờ học đúng kiểu suy giảm là chênh lệch đủ căn cứ.'],
            ['Thứ hai, lợi thế 0,025 đó không đi theo sang kiểu chưa thấy.',
             'Trên 4 kiểu chưa thấy, TrivialAugment đạt 0,927 và augmentation suy giảm đạt 0,921, nên hai cách chưa phân biệt được.',
             'Nói cách khác, học đúng kiểu suy giảm chỉ giúp thêm trên những kiểu mô hình đã gặp.'],
            ['Phát hiện thứ ba quan trọng nhất cho cách diễn giải.',
             'Khi chỉ giữ phép hình học, macro F1 là 0,884 trên kiểu đã thấy và 0,866 trên kiểu chưa thấy, đều thấp hơn baseline với 0,898 và 0,897.',
             'Kết quả này mới có 1 seed nên chưa đủ căn cứ, nhưng nó gợi ý rằng lợi ích của TrivialAugment chủ yếu đến từ các phép đổi sáng, màu và tương phản, vốn gần với các kiểu suy giảm của benchmark.',
             'Vì vậy nhóm em không kết luận rằng mô hình được lợi nhờ augmentation nói chung.']]))

SLIDES.append(slide(3, 'Đánh giá cuối', 'Đánh giá cuối trên tập test',
           '',
           '''    <img class="fig" src="assets/hinh/sau_he.png" style="width:989px;max-width:100%;padding:8px" alt="Macro F1 của sáu phương pháp trên kiểu đã thấy và chưa thấy">
    <div class="cap">Hình 6. Macro F1 của sáu phương pháp trên tập test (vạch lỗi: độ lệch chuẩn 3 seed)</div>''',
           ['<b>Huấn luyện lại &gt; bộ chọn &gt; không xử lý</b> ở cả kiểu đã thấy và chưa thấy',
            'Huấn luyện lại với augmentation suy giảm còn giảm ECE: <b>0,069 → 0,014</b>'],
           [['Slide này gom kết quả của sáu phương pháp trên tập test để nhìn tổng thể.',
             'Cột xanh là 14 kiểu suy giảm đã dùng khi huấn luyện, còn cột cam là 4 kiểu chưa thấy.',
             'Ba phương pháp bên trái giữ nguyên mô hình, còn ba phương pháp bên phải là huấn luyện lại với 3 seed.'],
            ['Trên 14 kiểu đã thấy, thứ tự từ thấp đến cao là để nguyên ảnh 0,869, bộ chọn 0,886, baseline huấn luyện lại 0,898, TrivialAugment 0,943 và augmentation suy giảm 0,968.',
             'Cần lưu ý 0,869 và 0,898 thuộc hai mô hình khác cấu hình, nên mỗi hướng chỉ được so với mốc của riêng nó.'],
            ['Trên 4 kiểu chưa thấy, thứ tự giữa hai hướng vẫn giữ nguyên nhưng khoảng cách hẹp lại: bộ chọn 0,861, baseline 0,897, TrivialAugment 0,927 và augmentation suy giảm 0,921.',
             'Ở nhóm này, hai phương án huấn luyện lại không còn phân biệt được với nhau.'],
            ['Oracle theo kiểu là mốc lý tưởng khi biết trước kiểu suy giảm.',
             'Mốc này chỉ cao hơn bộ chọn rất ít, nghĩa là dư địa để cải thiện bộ chọn bằng cách chọn kỹ thuật tốt hơn là không nhiều.'],
            ['Ngoài độ chính xác, huấn luyện lại với ảnh suy giảm còn làm ECE giảm từ 0,069 xuống 0,014, tức độ tin cậy mô hình báo sát với thực tế hơn.',
             'Nhóm em cũng thử đặt bộ chọn trước mô hình đã huấn luyện lại, nhưng macro F1 giảm 0,002, nên không cần kết hợp cả hai.']]))

SLIDES.append(slide(3, 'Kiểm chứng 1', 'Kiểm chứng 1. Đổi nguồn ảnh',
           '',
           '''    <div class="two" style="grid-template-columns:1040px 1fr;gap:26px;align-items:center">
      <div class="col"><ul>
        <li><b>Bối cảnh</b>: TN1–TN7 chỉ làm suy giảm ảnh nhân tạo; thực tế ảnh còn khác vườn, máy, cách chụp</li>
        <li><b>Mục tiêu</b> (RQ4): mô hình và các phương pháp có còn hiệu quả với ảnh <b>nguồn khác</b>?</li>
        <li><b>Giả thiết</b> (ghi trước khi chạy)<ul><li><b>G1</b>: đổi nguồn ảnh làm macro F1 của mô hình giảm <b>ít nhất 0,10</b></li><li><b>G2</b>: xử lý ảnh (kỹ thuật cố định, bộ chọn) <b>không giúp</b>, vì ảnh Mendeley không mờ hay nhiễu theo kiểu của benchmark</li><li><b>G3</b>: TrivialAugment <b>hơn</b> mô hình baseline rõ rệt, vì phép đổi màu, tương phản, hình học gần với khác biệt giữa hai nguồn</li></ul></li>
        <li><b>Đầu vào</b>: các phương pháp đã khóa trên DurianLDD<ul><li>1.676 ảnh sạch Mendeley, 4 lớp chung</li></ul></li>
        <li><b>Đầu ra</b>: macro F1, so với ảnh sạch DurianLDD</li></ul></div>
      <div class="srcshift"><img class="fig" src="assets/hinh/doi_nguon.png" style="width:928px;max-width:100%;padding:4px;margin:0 auto" alt="Macro F1 trên DurianLDD và Mendeley">
      <div class="cap">Hình 0. Macro F1 trên ảnh sạch, 4 lớp chung</div>
''' + tiles([('m_tao', 'Đốm tảo'), ('m_chay', 'Cháy lá'), ('m_khoe', 'Lá khỏe'), ('m_phomopsis', 'Phomopsis')], 4, 'gap:8px;margin-top:8px') + '''
      <div class="cap">Ảnh mẫu 4 lớp của Mendeley</div></div>
    </div>''',
           ['<b>G1 đúng</b>: giảm <b class="r">0,21</b> (0,969 → 0,756), không do lỗi dữ liệu (huấn luyện trên Mendeley đạt 0,951)',
            '<b>G2 đúng</b>: bộ chọn còn giảm 0,007',
            '<b>G3 sai</b>: TrivialAugment chỉ +0,021, chưa đủ căn cứ',
            '<b class="r">Chưa phương pháp nào</b> khắc phục được việc đổi nguồn ảnh'],
           [['Đến đây, mọi thực nghiệm đều dùng ảnh DurianLDD bị làm suy giảm nhân tạo, nên lá, vườn, máy chụp và người gán nhãn không hề thay đổi.',
             'Ngoài thực tế thì khác: ảnh có thể vẫn rõ nét nhưng lại đến từ một vườn khác, một máy khác và một cách chụp khác.',
             'Vì vậy nhóm em làm thêm hai phép kiểm chứng trên bộ Mendeley.',
             'Phép thứ nhất trả lời vế sau của câu hỏi thứ tư: mô hình và các phương pháp khắc phục có còn hiệu quả khi ảnh đến từ nguồn khác không.'],
            ['Trước khi chạy, nhóm em ghi sẵn ba giả thiết.',
             'Một, macro F1 của mô hình sẽ giảm ít nhất 0,10.',
             'Hai, xử lý ảnh sẽ không giúp được, vì ảnh Mendeley không mờ hay nhiễu theo kiểu của benchmark.',
             'Ba, TrivialAugment sẽ hơn baseline rõ rệt, vì các phép đổi màu, tương phản và hình học gần với khác biệt giữa hai nguồn ảnh.'],
            ['Đầu vào là các phương pháp đã khóa trên DurianLDD, không huấn luyện lại, cùng 1.676 ảnh Mendeley thuộc 4 lớp có ở cả hai bộ.',
             'Đầu ra là macro F1 trên Mendeley, so với validation của DurianLDD trên cùng 4 lớp đó.'],
            ['Ở hình bên phải, cả hai cột đều đo trên ảnh không bị làm suy giảm, nên chênh lệch chỉ đến từ việc đổi nguồn.',
             'Cột xám là DurianLDD, còn cột xanh là Mendeley.',
             'Mô hình không xử lý giảm từ 0,969 xuống 0,756, tức khoảng 0,21, và các phương pháp khác cũng chỉ đạt từ 0,75 đến 0,77.'],
            ['Đối chiếu lại, giả thiết thứ nhất đúng, và mức giảm này không do lỗi dữ liệu, vì khi huấn luyện ngay trên Mendeley mô hình vẫn đạt 0,951.',
             'Giả thiết thứ hai cũng đúng.',
             'Bộ chọn không những không giúp mà còn giảm thêm 0,007, vì các ngưỡng không còn phù hợp với nguồn mới: bộ chọn xử lý 13,1% ảnh Mendeley, trong khi trên DurianLDD chỉ là 1,4%.',
             'Giả thiết thứ ba thì sai, vì TrivialAugment chỉ hơn baseline 0,021 và không ổn định giữa các seed, có seed chỉ đạt 0,726, nên chưa đủ căn cứ.'],
            ['Tóm lại, chưa phương pháp nào trong đồ án khắc phục được việc đổi nguồn ảnh.',
             'Vậy vì sao mức giảm lại lớn như vậy, nhóm em xin phân tích ở slide tiếp theo.']]))

SLIDES.append(slide(3, 'Vì sao đổi nguồn ảnh', 'Vì sao đổi nguồn ảnh làm macro F1 giảm 0,21?',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 800px;gap:26px;align-items:center">
      <div class="col"><ul>
        <li><b>Không do lỗi dữ liệu</b>: huấn luyện ngay trên Mendeley đạt <b>0,951</b></li>
        <li><b>Không do cách nén ảnh</b>: nén Mendeley về đúng như DurianLDD (224, JPEG 75)<ul><li>Mô hình tham chiếu: 0,756 → 0,770 (+0,014, chưa phân biệt được)</li><li>Các mô hình huấn luyện lại còn giảm thêm 0,02–0,03</li></ul></li>
        <li><b>Lệch cả hai chiều</b>: huấn luyện trên Mendeley, thử trên DurianLDD<ul><li>0,989 → <b>0,555</b> (giảm 0,43, chiều xuôi giảm 0,22)</li><li>Cháy lá chỉ nhận đúng 17–59%</li></ul></li>
        <li><b>Không do nhãn mâu thuẫn</b>: huấn luyện gộp hai bộ<ul><li>DurianLDD <b>0,976</b>, Mendeley <b>0,985</b></li><li>Phomopsis → cháy lá: 27% → <b>0%</b></li></ul></li>
        <li><b>Cách chụp khác</b>: Mendeley cận một lá, DurianLDD cả cành, nền vườn</li></ul></div>
      <div><img class="fig" src="assets/hinh/doi_nguon_mau.png" style="width:100%;padding:6px" alt="Ảnh mẫu Mendeley và DurianLDD">
      <div class="cap">Hình 0. Ảnh mẫu theo lớp: Mendeley (4 cột trái) và DurianLDD (4 cột phải)</div></div>
    </div>''',
           ['Không do dữ liệu, cách nén hay nhãn: macro F1 giảm vì mô hình <b>chưa thấy nguồn ảnh mới</b>'],
           [['Mức giảm 0,21 khi đổi nguồn lớn hơn hẳn mức 0,093 do ảnh suy giảm, nên nhóm em lần lượt kiểm tra và loại trừ từng nguyên nhân.'],
            ['Đầu tiên là lỗi dữ liệu.',
             'Khả năng này bị loại, vì khi huấn luyện ngay trên Mendeley, mô hình vẫn đạt 0,951 trên ảnh sạch.'],
            ['Thứ hai là cách lưu ảnh.',
             'Ảnh DurianLDD lưu ở 224 × 224 với JPEG chất lượng 75, còn ảnh Mendeley là 400 × 400 với chất lượng 95.',
             'Nhóm em nén lại ảnh Mendeley cho giống hệt DurianLDD rồi đo lại.',
             'Mô hình tham chiếu chỉ tăng 0,014 với khoảng tin cậy còn chứa 0, còn các mô hình huấn luyện lại thậm chí giảm thêm 0,02 đến 0,03.',
             'Như vậy cách nén không giải thích được mức giảm.'],
            ['Thứ ba, nhóm em làm theo chiều ngược lại, tức huấn luyện trên Mendeley 4 lớp với 3 seed rồi thử trên DurianLDD.',
             'Mô hình đạt 0,989 trong miền nhưng chỉ còn 0,555 trên DurianLDD, giảm tới 0,43, và lớp cháy lá chỉ nhận đúng từ 17 đến 59%.',
             'Điều này cho thấy độ lệch xảy ra theo cả hai chiều, chứ không phải do một bộ kém hơn.',
             'Tuy vậy chiều ngược chỉ có 1.178 ảnh train, nên một phần mức giảm có thể do ít dữ liệu.'],
            ['Thứ tư là nhãn.',
             'Vì lỗi tập trung ở cặp Phomopsis và cháy lá, nhóm em nghi hai bộ gán nhãn mâu thuẫn ở hai lớp này.',
             'Để kiểm tra, nhóm em huấn luyện một mô hình trên cả hai bộ với 3 seed rồi đo trên validation của từng bộ.',
             'Mô hình đạt 0,976 trên DurianLDD và 0,985 trên Mendeley, còn tỉ lệ Phomopsis bị đoán thành cháy lá giảm từ 27% ở mô hình chỉ học DurianLDD xuống 0%.',
             'Nếu hai bộ thực sự mâu thuẫn thì một mô hình không thể phân biệt tốt cả hai cùng lúc, nên giả thuyết này bị loại.',
             'Cần lưu ý validation Mendeley chỉ có 167 ảnh.'],
            ['Loại trừ các khả năng trên, nguyên nhân còn lại là mô hình chưa từng thấy nguồn ảnh đó.',
             'Như hình bên phải, Mendeley chụp cận một lá, còn DurianLDD chụp cả cành trên nền vườn.',
             'Và khi có ảnh có nhãn từ nguồn mới để huấn luyện, khoảng giảm gần như biến mất.']]))

SLIDES.append(slide(3, 'Kiểm chứng 2', 'Kiểm chứng 2. Lặp lại toàn bộ quy trình trên Mendeley',
           '',
           '''    <div class="two" style="grid-template-columns:720px 1fr;gap:30px;align-items:center">
      <div class="col"><ul>
        <li><b>Mục tiêu</b>: kết luận RQ1–RQ3 có chỉ đúng riêng trên DurianLDD?</li>
        <li><b>Đầu vào</b>: Mendeley 6 lớp, 2.474 ảnh<ul><li>Train / val / test: 1.733 / 249 / 492</li></ul></li>
        <li><b>Làm lại từ đầu</b>, giữ nguyên cấu hình<ul><li>Swin-Tiny mới, 42 điều kiện</li><li>Kỹ thuật cố định, bộ chọn (giữ ngưỡng)</li><li>Huấn luyện lại, 1 seed</li></ul></li>
        <li><b>Đầu ra</b>: đối chiếu <b>5 kỳ vọng</b> ghi trước (<b>4/5</b> lặp lại)</li></ul></div>
      <div><img class="fig" src="assets/hinh/lap_lai.png" style="width:974px;max-width:100%;padding:6px" alt="Macro F1 của sáu phương pháp trên DurianLDD và Mendeley">
      <div class="cap">Hình 0. Macro F1 trung bình 42 điều kiện ảnh suy giảm (test)</div></div>
    </div>''',
           ['<b>K1</b> Thứ tự độ nhạy theo họ ảnh suy giảm giống DurianLDD: <b>lặp lại</b> ✓',
            '<b>K2</b> Không kỹ thuật cố định nào hơn trung bình, lợi ở vài cặp: <b>một phần</b> (các cặp có lợi khác)',
            '<b>K3</b> Bộ chọn tăng F1: <b>lặp lại</b> ✓',
            '<b>K4</b> Thứ tự huấn luyện lại: <b>lặp lại</b> ✓',
            '<b>K5</b> TrivialAugment hình học không có lợi: <b>lặp lại</b> ✓'],
           [['Phép kiểm chứng thứ hai trả lời một câu hỏi khác: kết luận của ba câu hỏi đầu có chỉ đúng riêng trên DurianLDD hay không.'],
            ['Để kiểm tra, nhóm em làm lại mọi thực nghiệm chính trên Mendeley với đủ 6 lớp gốc, gồm 2.474 ảnh chia thành 1.733 ảnh train, 249 ảnh validation và 492 ảnh test.',
             'Mọi cấu hình đã khóa từ DurianLDD được giữ nguyên.',
             'Cụ thể, nhóm em huấn luyện một Swin-Tiny mới trên Mendeley, tạo lại 42 điều kiện ảnh suy giảm, thử 4 kỹ thuật xử lý cố định và áp dụng bộ chọn với nguyên ngưỡng cũ.',
             'Nhóm em cũng huấn luyện lại bằng augmentation suy giảm, TrivialAugment và TrivialAugment hình học, mỗi cách 1 seed.',
             'Trước khi chạy, nhóm em ghi sẵn 5 kỳ vọng để đối chiếu.'],
            ['Hình bên phải đặt hai bộ cạnh nhau, mỗi phương pháp giữ cùng một màu, và giá trị là macro F1 trung bình 42 điều kiện trên tập test.',
             'Có thể thấy thứ tự các phương pháp gần như giống hệt nhau ở hai bộ.',
             'Bộ chọn vẫn cao hơn không xử lý, với 0,886 so với 0,869 trên DurianLDD và 0,882 so với 0,863 trên Mendeley.',
             'Augmentation suy giảm vẫn cao nhất ở cả hai bộ với 0,968 và 0,947, TrivialAugment đứng thứ hai, còn TrivialAugment hình học không hơn baseline ở cả hai.',
             'Trên Mendeley, cột baseline trùng với cột không xử lý vì chỉ có 1 seed.'],
            ['Đối chiếu với 5 kỳ vọng đã ghi trước, có bốn kỳ vọng được lặp lại.',
             'Thứ tự gây hại của 14 kiểu suy giảm tương tự DurianLDD, với hệ số Spearman 0,80.',
             'Bộ chọn tăng macro F1 mà không làm giảm kết quả trên ảnh sạch.',
             'Thứ tự huấn luyện lại vẫn là augmentation suy giảm, rồi đến TrivialAugment, rồi baseline.',
             'Và TrivialAugment hình học vẫn không có lợi.',
             'Kỳ vọng còn lại chỉ đúng một phần: vẫn không có kỹ thuật cố định nào tốt hơn trung bình, nhưng các cặp kỹ thuật có lợi lại khác với DurianLDD.'],
            ['Như vậy các kết luận chính của RQ1 đến RQ3 không chỉ đúng riêng trên một bộ dữ liệu.',
             'Tuy nhiên phép kiểm tra này mới chạy 1 seed, nên mức bằng chứng yếu hơn kết quả trên DurianLDD.']]))

SLIDES.append(slide(3, 'Phân tích lỗi', 'Phân tích lỗi bằng Grad-CAM',
           '',
           '''    <div class="two" style="grid-template-columns:660px 1fr;gap:50px;align-items:center">
      <img class="fig" src="assets/img/gradcam.jpg" style="width:660px;margin:0;padding:6px" alt="Grad-CAM trên ba ảnh lá bị rầy">
      <div class="gc" style="height:600px"><div><b style="color:#1f6b2c">Xử lý có ích</b><br>Ảnh phân giải thấp được làm nét, nên mô hình dự đoán đúng trở lại.</div><div><b class="r">Xử lý gây hại</b><br>Ảnh tương phản thấp bị bộ chọn nhận nhầm là ảnh mờ. Sau khi làm nét, vùng chú ý chuyển sang cành cây và dự đoán sai.</div><div><b>Không phục hồi được</b><br>Tương phản quá cao đã xóa mất chi tiết, nên cả hai phương pháp đều dự đoán sai.</div></div>
    </div>''',
           ['48 ca, 4 loại: bộ chọn sửa đúng thì chú ý quay về vùng ảnh sạch (IoU <b>0,44 → 0,61</b>)',
            'Huấn luyện lại giữ chú ý gần ảnh sạch hơn ở <b>7/8</b> nhóm ca'],
           [['Các con số cho biết mô hình đúng hay sai, nhưng chưa cho biết vì sao.',
             'Vì vậy nhóm em phân tích lỗi bằng Grad-CAM, trong đó vùng màu đỏ là vùng ảnh hưởng nhiều nhất đến dự đoán.'],
            ['Nhóm em chọn 48 ca ở mức 3 trên tập test, gồm 4 loại: bộ chọn sửa đúng, bộ chọn làm sai, lớp rầy bị đoán nhầm và huấn luyện lại sửa được.',
             'Mỗi loại lấy 6 ca cho kiểu đã thấy và 6 ca cho kiểu chưa thấy, tức 8 nhóm ca.',
             'Với mỗi ca, nhóm em so vùng chú ý trên ảnh sạch, ảnh suy giảm và ảnh sau xử lý.'],
            ['Hình bên trái là ba ví dụ, ứng với ba dòng chữ bên phải.',
             'Ở hàng đầu, ảnh độ phân giải thấp ban đầu bị đoán sai, nhưng sau khi được làm nét thì mô hình đoán đúng trở lại.',
             'Ở hàng thứ hai, ảnh tương phản thấp vốn được đoán đúng, nhưng bộ chọn nhận nhầm là ảnh mờ và làm nét, khiến vùng chú ý chuyển sang cành phía sau và dự đoán bị sai.',
             'Ở hàng thứ ba, tương phản quá cao đã xóa mất chi tiết, nên cả bộ chọn lẫn mô hình huấn luyện lại đều không cứu được.'],
            ['Để đo mức thay đổi, nhóm em dùng IoU giữa vùng chú ý trên ảnh suy giảm và trên ảnh sạch, IoU càng cao thì vùng chú ý càng giống ảnh sạch.',
             'Khi bộ chọn sửa đúng, IoU tăng từ 0,44 lên 0,61, tức vùng chú ý quay về gần ảnh sạch.',
             'Ngược lại, cả 6 ca bộ chọn làm sai ở kiểu đã thấy đều do làm nét mạnh, và vùng chú ý bị kéo ra mép ảnh.',
             'Mô hình huấn luyện lại giữ vùng chú ý gần ảnh sạch hơn mô hình gốc ở 7 trên 8 nhóm ca.',
             'Riêng lớp rầy bị đoán nhầm, nhóm em chưa xác nhận được nguyên nhân là do chú ý lệch ra mép, vì ngay trên ảnh sạch vùng chú ý đã lệch sẵn.'],
            ['Phân tích này có hai giới hạn.',
             'Các ca được chọn theo kết quả đúng sai nên không đại diện cho toàn bộ tập test.',
             'Grad-CAM cũng chỉ định vị ở mức thô, nên nhóm em chỉ đọc xu hướng chung chứ không dùng nó để kết luận về nguyên nhân.']]))

SLIDES.append(slide(4, 'Kết luận', 'Kết luận: trả lời bốn câu hỏi nghiên cứu',
           '',
           '''    <div class="rqgrid"><div class="rqc"><div class="rqq"><b>RQ1</b> Khi chất lượng ảnh suy giảm, kết quả phân loại bị ảnh hưởng ở mức độ nào?</div><div class="rqa"><ul><li>Macro F1 giảm từ 0,962 xuống 0,869 (<b>−0,093</b>)</li><li>Nặng nhất ở mức 3: <b>JPEG</b> −0,375 và <b>mờ</b> −0,304</li><li>Lớp <b>rầy</b> chịu ảnh hưởng lớn nhất: recall còn <b>9%</b> khi mờ nặng</li></ul></div></div><div class="rqc"><div class="rqq"><b>RQ2</b> Để khắc phục, xử lý ảnh hay huấn luyện lại mô hình hiệu quả hơn?</div><div class="rqa"><ul><li><b>Huấn luyện lại</b> tăng <b>+0,070</b>, hiệu quả hơn khoảng <b>4 lần</b></li><li>Xử lý ảnh chỉ tăng <b>+0,017</b> (biết trước kiểu suy giảm: +0,020)</li></ul></div></div><div class="rqc"><div class="rqq"><b>RQ3</b> Chọn kỹ thuật theo từng ảnh có hơn dùng một kỹ thuật cho mọi ảnh không?</div><div class="rqa"><ul><li><b>Có</b>: bộ chọn tăng <b>+0,017</b> (KTC 0,014–0,020)</li><li>Kỹ thuật cố định tốt nhất chỉ tăng <b>+0,001</b></li><li>Chỉ <b>5/33</b> cặp (kỹ thuật × kiểu suy giảm) có lợi</li><li>Mức tăng nhỏ: <b>1,7</b> điểm phần trăm</li></ul></div></div><div class="rqc"><div class="rqq"><b>RQ4</b> Kết quả có còn đúng với kiểu suy giảm mới hoặc ảnh từ nguồn khác không?</div><div class="rqa"><ul><li><b>Kiểu mới: còn đúng</b> (0,921–0,927 so với 0,897)</li><li><b>Bộ thứ hai: 4/5 kết luận lặp lại</b> (độ nhạy, bộ chọn, huấn luyện lại, TrivialAugment hình học); khác ở cặp kỹ thuật có lợi</li><li><b>Nguồn ảnh khác: không</b> (giảm 0,21); cần thêm ảnh có nhãn của nguồn mới</li></ul></div></div></div>''',
           ['Ảnh suy giảm làm giảm macro F1, <b>huấn luyện lại</b> khắc phục tốt nhất; <b>đổi nguồn ảnh</b> cần thêm ảnh có nhãn từ nguồn mới'],
           [['Quay lại bốn câu hỏi nghiên cứu đặt ra ở đầu bài, nhóm em xin trả lời lần lượt.'],
            ['Với câu hỏi thứ nhất, suy giảm chất lượng ảnh làm macro F1 giảm từ 0,962 xuống 0,869, tức 0,093, và 34 trên 42 điều kiện giảm có ý nghĩa thống kê.',
             'Mức giảm không đều giữa các kiểu: nén JPEG và mờ gây hại nặng nhất, còn lớp rầy chịu ảnh hưởng nhiều nhất vì dấu hiệu bệnh rất nhỏ.'],
            ['Với câu hỏi thứ hai, huấn luyện lại bằng ảnh suy giảm tăng 0,070, gấp khoảng bốn lần mức 0,017 của xử lý ảnh.',
             'Ngay cả khi biết trước kiểu suy giảm, xử lý ảnh cũng chỉ tăng 0,020.',
             'Điều này cho thấy muốn mô hình bền với ảnh kém thì cần thay đổi cách mô hình học, chứ không chỉ sửa ảnh đầu vào.'],
            ['Với câu hỏi thứ ba, câu trả lời là có.',
             'Bộ chọn tăng 0,017 và có ý nghĩa thống kê, trong khi kỹ thuật cố định tốt nhất chỉ tăng 0,001.',
             'Lý do là mỗi kỹ thuật chỉ có lợi với số ít kiểu suy giảm, cụ thể 5 trên 33 cặp, nên phải chọn đúng kỹ thuật cho đúng ảnh.',
             'Dù vậy, mức tăng này vẫn còn nhỏ.'],
            ['Câu hỏi thứ tư có câu trả lời hai mặt.',
             'Với kiểu suy giảm chưa thấy, các kết luận vẫn đúng, vì huấn luyện lại đạt 0,921 đến 0,927 so với 0,897 của baseline.',
             'Khi lặp lại toàn bộ quy trình trên Mendeley, 4 trong 5 kỳ vọng ghi trước cũng được lặp lại.',
             'Ngược lại, khi đổi sang nguồn ảnh khác, macro F1 giảm 0,21 và không phương pháp xử lý ảnh hay augmentation nào khắc phục được.',
             'Nguyên nhân không nằm ở dữ liệu, cách nén hay nhãn, mà ở việc mô hình chưa thấy nguồn đó.',
             'Chỉ khi thêm ảnh có nhãn của nguồn mới vào huấn luyện thì macro F1 mới lên 0,985 mà không mất điểm trên DurianLDD.']]))

SLIDES.append(slide(4, 'Giá trị và hạn chế', 'Đóng góp, hạn chế và hướng phát triển',
           '',
           '''    <div class="box g" style="margin-bottom:16px;display:flex;gap:28px;align-items:center"><div style="flex:1"><h3 style="font-size:42px">Kết quả cho thấy</h3><ul>
      <li>Xử lý ảnh cổ điển chỉ tăng <b class="r">+0,017</b>; lợi ích rõ nhất là làm nét với ảnh mờ</li>
      <li>Huấn luyện lại tăng <b class="r">+0,070</b> kể cả trên kiểu chưa thấy</li>
      <li>Đổi nguồn ảnh giảm <b class="r">0,21</b>, lớn hơn mức giảm do ảnh suy giảm (0,093)</li>
      <li>Bộ dữ liệu thứ hai: <b class="r">4/5</b> kết luận lặp lại</li></ul></div>
      <svg class="mini" viewBox="0 0 700 290" width="640" height="265" role="img" aria-label="Thay đổi macro F1"><text x="350" y="26" text-anchor="middle" font-size="24" font-weight="700" fill="#1f3a30">Thay đổi macro F1</text><line x1="500" y1="44" x2="500" y2="284" stroke="#33584c" stroke-width="2"/><g font-size="23" fill="#1f3a30"><text x="190" y="86" text-anchor="end">Ảnh suy giảm</text><rect x="422" y="62" width="78" height="38" rx="3" fill="#e45756"/><text x="414" y="90" text-anchor="end" font-weight="700">−0,093</text><text x="190" y="146" text-anchor="end">Đổi nguồn ảnh</text><rect x="290" y="122" width="210" height="38" rx="3" fill="#b83a3a"/><text x="282" y="150" text-anchor="end" font-weight="700">−0,210</text><text x="190" y="206" text-anchor="end">Xử lý ảnh</text><rect x="500" y="182" width="17" height="38" rx="3" fill="#8aa0b8"/><text x="528" y="210" font-weight="700">+0,017</text><text x="190" y="266" text-anchor="end">Huấn luyện lại</text><rect x="500" y="242" width="70" height="38" rx="3" fill="#4a9a6b"/><text x="582" y="270" font-weight="700">+0,070</text></g></svg></div>
    <div class="two" style="align-items:stretch"><div class="box"><h3 style="font-size:42px">Hạn chế</h3><ul><li>Mức tăng của bộ chọn nhỏ</li><li>Đổi nguồn ảnh cần thêm ảnh có nhãn</li><li>Ảnh suy giảm mô phỏng; vài phép đo chỉ 1 seed</li><li>Chỉ thử trên Swin-Tiny</li></ul></div><div class="box"><h3 style="font-size:42px">Hướng phát triển</h3><ul><li>Thu thập ảnh thực địa có ghi vườn và thiết bị</li><li>Hiệu chỉnh bộ chọn theo từng nguồn ảnh</li><li>Kết hợp hai cách huấn luyện lại</li><li>Thử thêm kiến trúc khác</li></ul></div></div>''',
           [],
           [['Từ các câu trả lời trên, nhóm em tóm lại đóng góp, hạn chế và hướng phát triển của đồ án.'],
            ['Ô phía trên là những gì kết quả cho thấy.',
             'Xử lý ảnh cổ điển chỉ tăng 0,017, và lợi ích rõ nhất là làm nét ảnh mờ.',
             'Huấn luyện lại với ảnh suy giảm tăng 0,070 và giữ được lợi thế trên các kiểu chưa từng thấy.',
             'Đổi nguồn ảnh làm macro F1 giảm 0,21, lớn hơn nhiều so với mức 0,093 do ảnh suy giảm.',
             'Nghĩa là khi đem ra thực tế, khác biệt về nguồn ảnh có thể là rủi ro lớn hơn cả chất lượng ảnh.',
             'Bên cạnh đó, 4 trong 5 kết luận được lặp lại trên bộ dữ liệu thứ hai.'],
            ['Đồ án vẫn còn một số hạn chế.',
             'Mức tăng của bộ chọn còn nhỏ.',
             'Việc đổi nguồn ảnh chỉ khắc phục được khi có thêm ảnh có nhãn của nguồn mới, chưa có cách nào không cần dữ liệu mới.',
             'Ngoài ra ảnh suy giảm đều là mô phỏng, một số phép đo mới chạy một seed, và các cách khắc phục mới được thử trên Swin-Tiny.'],
            ['Từ những hạn chế đó, nhóm em đề ra bốn hướng phát triển.',
             'Một là thu thập ảnh thực địa có ghi rõ vườn và thiết bị chụp.',
             'Hai là hiệu chỉnh bộ chọn theo từng nguồn ảnh.',
             'Ba là kết hợp hai cách huấn luyện lại.',
             'Và bốn là thử thêm các kiến trúc khác.']]))

# (tác giả, tên bài, link, nơi đăng)
REFERENCES = [
    ('T. B. Nguyen-Tat, D. T. Nong', 'Lightweight deep learning framework and real-world dataset for durian leaf disease detection in smart agriculture', DLDD, '<i>Displays</i>, 93, 103451, 2026'),
    ('T. N. Thanh et al', 'A durian leaf image dataset of common diseases in Vietnam for agricultural diagnosis', MEND, '<i>Data in Brief</i>, 61, 111845, 2025'),
    ('Z. Liu et al', 'Swin Transformer: Hierarchical vision transformer using shifted windows', SWIN, '<i>ICCV</i>, 9992–10002, 2021'),
    ('S. G. Müller, F. Hutter', 'TrivialAugment: Tuning-free yet state-of-the-art data augmentation', TA, '<i>ICCV</i>, 2021'),
    ('D. Hendrycks, T. Dietterich', 'Benchmarking neural network robustness to common corruptions and perturbations', INC, '<i>ICLR</i>, 2019'),
    ('Y. Pei et al', 'Effects of image degradations to CNN-based image classification', PEI, 'arXiv:1810.05552, 2018'),
    ('K. Xiang, D. Shi, X. Zhu', 'Quantifying the reliability gap in cross-domain plant disease classification', XIANG, '<i>Frontiers in Plant Science</i>, 17, 1826962, 2026'),
]

SLIDES.append(slide(5, 'Tài liệu tham khảo', 'Tài liệu tham khảo', '',
           '    <div id="refs">' + ''.join(f'<p>{authors}. {link(name, url)}. {venue}.</p>' for authors, name, url, venue in REFERENCES) + '</div>', '',
           [['Đây là các tài liệu chính được nhắc đến trong bài trình bày.',
             'Trong đó có hai bộ dữ liệu, mô hình Swin Transformer, TrivialAugment, bộ chuẩn ImageNet-C và hai nghiên cứu liên quan.',
             'Danh sách đầy đủ nằm trong báo cáo.']]))

SLIDES.append(cover('Cảm ơn', 'Kết thúc', '''  <div class="thanks">
    <div>Cảm ơn thầy và các bạn đã lắng nghe</div>
    <p>Nhóm 6: Vũ Thị Ngọc Mai, Lê Hoàng Thái<br>Mã nguồn: github.com/meo225/durian-leaf-disease-robustness</p>
  </div>''',
           [['Phần trình bày của nhóm em đến đây là hết.',
             'Em cảm ơn thầy và các bạn đã lắng nghe, và nhóm em rất mong nhận được câu hỏi cũng như góp ý.'],
            ['<b>Câu hỏi có thể gặp</b>'],
            ['<b>Vì sao xử lý ảnh có mức tăng thấp?</b>',
             'Vì một kỹ thuật có lợi cho kiểu suy giảm này lại có thể gây hại cho kiểu khác.',
             'Ngay cả khi biết trước kiểu suy giảm, mức tăng cũng chỉ khoảng 0,02.'],
            ['<b>Vì sao không so trực tiếp 0,968 với 0,869?</b>',
             'Vì hai mô hình có cấu hình huấn luyện khác nhau.',
             'Mốc so sánh đúng của huấn luyện lại là 0,898.'],
            ['<b>Nếu đưa ảnh thực tế hoàn toàn mới vào thì sao?</b>',
             'Phép kiểm chứng trên Mendeley cho thấy macro F1 có thể giảm khoảng 0,21 dù ảnh vẫn rõ nét.',
             'Muốn dùng ở một vườn mới, cách hiệu quả nhất là gán nhãn thêm ảnh của vườn đó và huấn luyện cùng dữ liệu cũ, khi đó macro F1 lên 0,985 mà không mất điểm trên DurianLDD.'],
            ['<b>Tập test có được dùng nhiều lần không?</b>',
             'Có.',
             'Trước lần đánh giá cuối, tập test đã được mở khi đo độ nhạy và khảo sát các kỹ thuật xử lý, và các lần mở được ghi ở manifests/SPLIT_PROTOCOL.md, mục 3.4.',
             'Mô hình và các ngưỡng đều được chọn trên validation, nhưng nhóm em không xem tập test là hoàn toàn mới.'],
            ['<b>Tập test có ảnh hưởng đến thiết kế bộ chọn không?</b>',
             'Có một phần.',
             'Danh sách kỹ thuật đưa vào bộ chọn dựa trên kết quả khảo sát ở tập test, còn các ngưỡng chỉ được chọn trên validation.',
             'Khi lặp lại trên Mendeley với cùng luật và ngưỡng, bộ chọn vẫn tăng khoảng 0,02.'],
            ['<b>Swin-Tiny có được chọn từ đầu không?</b>',
             'Không.',
             'Mô hình tham chiếu ban đầu là ConvNeXt-Tiny, còn Swin-Tiny được bổ sung sau khi nhóm em đã có kết quả test của ConvNeXt-Tiny.',
             'Quyết định đổi chỉ dựa trên số liệu validation với 3 lần chạy.'],
            ['<b>Vì sao dùng ảnh tuyết?</b>',
             'Các kiểu này lấy từ bộ chuẩn có sẵn và được phân vào nhóm test theo một quy tắc cố định trước khi xem kết quả, để tránh chọn kiểu có lợi.',
             'Hạn chế là quy tắc đó không xét mức phù hợp với điều kiện vườn sầu riêng.']]))


# Người trình bày, theo phân công ở buổi giữa kỳ: Thái nói trang 6 đến 12 (cấu hình, benchmark, ba hướng, TN1 đến TN4),
# Mai nói các trang còn lại. Slide có nội dung mới so với giữa kỳ thì để trống.
THAI = {'Benchmark 14 × 3', 'Độ đo đánh giá', 'Cấu hình huấn luyện', 'TN1 Baseline Model', 'TN2 Độ nhạy',
        'TN3 Một kỹ thuật cố định', 'TN4 Huấn luyện lại', 'Phân tích lỗi',
        'Kết luận', 'Giá trị và hạn chế', 'Tài liệu tham khảo', 'Cảm ơn'}
MAI = {'Đánh giá cuối', 'Kiểm chứng 1', 'Kiểm chứng 2', 'Vì sao đổi nguồn ảnh', 'Hai hướng tiếp cận', 'TN6 Kiểu suy giảm chưa thấy', 'Trang bìa', 'Giới thiệu bài toán', 'Nghiên cứu liên quan', 'Câu hỏi nghiên cứu', 'Phương pháp thực hiện', 'Bộ dữ liệu',
       'TN5 Bộ chọn', 'TN7 TrivialAugment'}


def nguoi_noi(match):
    toc = match.group(1)
    who = 'Thái' if toc in THAI else 'Mai' if toc in MAI else ''
    # Không hiện trên slide, chỉ ghi vào thuộc tính để ô lời thuyết trình biết ai nói
    return match.group(0)[:-1] + (f' data-who="{who}"' if who else '') + '>'


def build():
    slides = ''.join(f'<!-- {number} -->\n{content}' for number, content in enumerate(SLIDES, 1))
    slides = re.sub(r'<section class="slide[^"]*"[^>]*data-title="([^"]*)"[^>]*>', nguoi_noi, slides)
    # Đánh số hình theo thứ tự xuất hiện, để chèn hay bỏ slide không phải sửa tay
    counter = iter(range(1, 100))
    slides = re.sub(r'<div class="cap">Hình \d+\.', lambda m: f'<div class="cap">Hình {next(counter)}.', slides)
    return (HERE / 'khung.html').read_text(encoding='utf-8').replace('{{SLIDES}}', slides)


if __name__ == '__main__':
    (HERE / 'index.html').write_text(build(), encoding='utf-8', newline='\n')
    print(f'{len(SLIDES)} slide')
