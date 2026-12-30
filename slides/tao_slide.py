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
    """Lời thuyết trình, ẩn trên slide và hiện ở ô bên dưới."""
    return f'  <aside class="notes">{"".join(f"<p>{x}</p>" for x in notes)}</aside>\n'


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
           ['Em chào thầy và các bạn. Nhóm em là nhóm 6, gồm Ngọc Mai và Hoàng Thái.',
            'Đồ án của nhóm em đánh giá độ bền của mô hình phân loại bệnh lá sầu riêng khi chất lượng ảnh đầu vào suy giảm, đồng thời so sánh hai hướng khắc phục là xử lý ảnh trước khi phân loại và huấn luyện lại mô hình.']))

SLIDES.append(slide(0, 'Giới thiệu bài toán', 'Giới thiệu bài toán',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 1.25fr;gap:28px;align-items:stretch">
        <div class="box"><h3>Bối cảnh</h3><ul><li>Mô hình thường được huấn luyện và đánh giá trên <b>ảnh rõ nét</b></li><li>Ảnh chụp ngoài vườn có thể bị <b>mờ, thiếu sáng, nhiễu, nén</b> nên mô hình dễ nhận diện sai</li></ul></div>
        <div class="box g"><h3>Định nghĩa bài toán</h3><ul><li><b>Đầu vào</b>: ảnh màu lá sầu riêng 224×224 (sạch hoặc đã suy giảm)</li><li><b>Đầu ra</b>: một trong 5 lớp bên dưới</li><li><b>Mục tiêu</b>: đo mức giảm khi ảnh suy giảm và so sánh các cách khắc phục</li></ul></div>
    </div>
    <div class="intro-pics">''' + tiles([('s_sach', '<b>Ảnh rõ</b>'), ('s_blur', 'Mờ'), ('s_lowlight', 'Thiếu sáng'), ('s_noise', 'Nhiễu')], 2, 'gap:6px 10px') + '''<div class="sep"></div><img class="lop" src="assets/img/nam_lop.jpg" alt="Năm lớp"></div>''',
           [f'{link("Xiang và cộng sự (2026)", XIANG)}: ResNet-50 giảm từ <b>99,73%</b> trên ảnh phòng thí nghiệm còn <b class="r">32,05%</b> trên ảnh thực địa'],
           ['Hàng ảnh bên dưới, bên trái là cùng một chiếc lá; bên phải là năm lớp cần phân loại. Ảnh đầu là ảnh gốc, ba ảnh còn lại được mô phỏng mờ, thiếu sáng và nhiễu. Đây là những lỗi có thể gặp khi chụp bằng điện thoại ngoài vườn, và chúng làm dấu hiệu bệnh khó quan sát hơn.',
            'Về mặt kỹ thuật, đây là bài toán phân loại ảnh. Đầu vào là một ảnh màu lá sầu riêng kích thước 224×224, có thể là ảnh sạch hoặc ảnh đã suy giảm. Đầu ra là một trong năm lớp: đốm tảo, rầy gây hại, lá khỏe, cháy lá và đốm Phomopsis. Mục tiêu của đồ án là đo mức giảm độ chính xác khi ảnh suy giảm, và so sánh các cách khắc phục.',
            'Các mô hình phân loại bệnh lá thường được đánh giá trên ảnh cùng nguồn với ảnh huấn luyện. Nghiên cứu của Xiang và cộng sự năm 2026 cho thấy độ chính xác của ResNet-50 giảm từ 99,73% trên ảnh phòng thí nghiệm xuống 32,05% trên ảnh thực địa. Kết quả đó gộp cả việc đổi nguồn ảnh, nên nhóm em tách riêng yếu tố chất lượng ảnh để đo trên lá sầu riêng.']))

RQS = qs = [('RQ1', 'Khi chất lượng ảnh suy giảm, kết quả phân loại bệnh lá sầu riêng bị <b>ảnh hưởng ở mức độ nào</b>?'),
      ('RQ2', 'Để khắc phục ảnh hưởng đó, <b>xử lý ảnh</b> hay <b>huấn luyện lại</b> mô hình mang lại hiệu quả cao hơn?'),
      ('RQ3', 'Trong hướng xử lý ảnh, chọn kỹ thuật <b>theo từng ảnh</b> có hiệu quả hơn dùng một kỹ thuật cho mọi ảnh không?'),
      ('RQ4', 'Các kết quả trên có còn đúng khi gặp <b>kiểu suy giảm mới</b> hoặc ảnh từ <b>nguồn khác</b> không?')]
SLIDES.append(slide(0, 'Nghiên cứu liên quan', 'Nghiên cứu liên quan',
           [f'{link("<b>DurianLSNet (2026)</b>", DLDD)}: mô hình nhẹ đạt độ chính xác <b>93,82%</b> trên tập kiểm tra của chính bộ ảnh đã dùng để huấn luyện, một ca sai được ghi nhận do <b>thiếu sáng</b>',
            f'{link("<b>ImageNet-C (2019)</b>", INC)}: <b>15 kiểu</b> suy giảm, mỗi kiểu <b>5 mức</b>, trên ảnh tự nhiên<span class="use">Mẫu thiết kế bộ ảnh suy giảm theo kiểu và mức; 4 kiểu được dùng làm kiểm tra kiểu chưa thấy</span>',
            f'{link("<b>Pei và cộng sự (2018)</b>", PEI)}: suy giảm ảnh làm giảm độ chính xác của CNN, <b>huấn luyện trên ảnh suy giảm</b> hiệu quả hơn chỉ xử lý ảnh<span class="use">Gợi ý so sánh hai hướng khắc phục: xử lý ảnh và huấn luyện lại mô hình</span>'],
           '    <div class="gap"><b>Khoảng trống:</b> các xu hướng trên chủ yếu được xác lập với ảnh tự nhiên. Với bệnh lá sầu riêng, nơi dấu hiệu bệnh nhỏ và khó phân biệt, cần kiểm tra lại:<ul><li><b>Mức ảnh hưởng</b> của từng kiểu và mức suy giảm đến từng lớp bệnh</li><li><b>Hiệu quả tương đối</b> của xử lý ảnh và huấn luyện lại, so trong cùng một giao thức</li></ul></div>', '',
           ['Nhóm em điểm lại ba nghiên cứu và cho biết mỗi nghiên cứu đóng góp gì cho đồ án.',
            'DurianLSNet là một mô hình nhẹ, gồm khoảng 1,2 triệu tham số, nhận diện 5 lớp bệnh lá sầu riêng trên bộ ảnh 4.437 ảnh. Mô hình đạt độ chính xác 93,82% trên tập kiểm tra tách từ chính bộ ảnh đó, tức cùng nguồn với ảnh huấn luyện. Bài cũng mô tả một ca nhận diện sai do thiếu sáng. Bộ ảnh này là dữ liệu chính của nhóm em.',
            'ImageNet-C gồm 15 kiểu suy giảm, mỗi kiểu 5 mức, xây dựng trên ảnh tự nhiên. Nhóm em lấy cách thiết kế theo kiểu và mức này để dựng bộ ảnh suy giảm cho lá sầu riêng, và dùng 4 kiểu từ bộ này làm kiểm tra kiểu chưa thấy.',
            'Pei và cộng sự nghiên cứu ảnh hưởng của suy giảm ảnh đến CNN và thấy huấn luyện trên ảnh suy giảm hiệu quả hơn chỉ xử lý ảnh. Đây là cơ sở cho việc nhóm em so sánh hai hướng khắc phục.',
            'Các nghiên cứu này chủ yếu được thực hiện trên ảnh tự nhiên hoặc ảnh cùng nguồn. Với lá sầu riêng, nơi dấu hiệu bệnh nhỏ như vết rầy chích, nhóm em kiểm tra lại các xu hướng đó và so hai hướng khắc phục trong cùng một giao thức.']))

SLIDES.append(slide(0, 'Câu hỏi nghiên cứu', 'Câu hỏi nghiên cứu',
           '',
           '    <div class="qs" style="font-size:44px;gap:44px 24px;grid-template-columns:190px 1fr">' + ''.join(f'<b>{a}</b><span>{b}</span>' for a, b in qs) + '</div>', '',
           ['Từ khoảng trống đó, đồ án đặt ra bốn câu hỏi nghiên cứu.',
            'Câu thứ nhất đo mức ảnh hưởng của chất lượng ảnh. Câu thứ hai so sánh xử lý ảnh với huấn luyện lại. Câu thứ ba xét riêng hướng xử lý ảnh, xem việc chọn kỹ thuật theo từng ảnh có hơn dùng một kỹ thuật cố định hay không.',
            'Câu thứ tư được bổ sung sau giữa kỳ, nhằm kiểm tra các kết quả trên với kiểu suy giảm chưa thấy và với một nguồn ảnh khác.']))

SLIDES.append(slide(1, 'Phương pháp thực hiện', 'Phương pháp thực hiện',
           '',
           quy_trinh(),
           '',
           ['Đây là phương pháp nghiên cứu của đồ án, đọc từ trái sang phải. Các nhãn RQ cho biết mỗi câu hỏi được trả lời ở bước nào.',
            'Từ bộ DurianLDD, nhóm em gom các ảnh gần trùng rồi chia thành tập train, validation và test. Tiếp theo, nhóm em tạo 42 điều kiện ảnh suy giảm để đo mức ảnh hưởng.',
            'Sau đó quy trình tách thành hai nhánh. Nhánh trên là xử lý ảnh: bộ chọn xử lý từng ảnh rồi đưa vào mô hình giữ nguyên. Nhánh dưới là huấn luyện lại mô hình bằng TrivialAugment hoặc augmentation suy giảm.',
            'Hai nhánh được đánh giá trên cùng 888 ảnh test. Độ đo chính là macro F1, tức trung bình F1 của năm lớp, nên mỗi lớp có trọng số như nhau. Độ đo phụ là ECE, cho biết độ tin cậy của mô hình có sát với tỉ lệ dự đoán đúng hay không. Bước cuối kiểm chứng kết quả với kiểu suy giảm chưa thấy và với một nguồn ảnh khác.']))

SLIDES.append(slide(1, 'Hai hướng tiếp cận', 'Hai hướng tiếp cận: xử lý ảnh và huấn luyện lại mô hình',
           '',
           hai_huong(),
           '',
           ['Nhóm em so sánh hai hướng khắc phục, khác nhau ở vị trí can thiệp.',
            'Ở hướng thứ nhất, ảnh suy giảm được bộ chọn xử lý trước khi phân loại. Mô hình được giữ nguyên, trọng số không thay đổi.',
            'Ở hướng thứ hai, phép biến đổi được áp dụng lên ảnh huấn luyện và mô hình được huấn luyện lại, nên trọng số thay đổi, thể hiện bằng mũi tên vòng trên sơ đồ. Khi dự đoán, ảnh suy giảm được đưa thẳng vào mô hình.',
            'Hướng thứ hai có hai phương án. TrivialAugment chọn ngẫu nhiên một phép biến đổi tổng quát cho mỗi ảnh. Augmentation suy giảm dùng chính 14 kiểu suy giảm vừa trình bày.']))

SLIDES.append(slide(2, 'Bộ dữ liệu', 'Bộ dữ liệu',
           '',
           f'''    <img class="fig" src="assets/img/nam_lop.jpg" style="width:1240px" alt="Ảnh mẫu của năm lớp trong DurianLDD">
    <div class="cap">Hình 0. Ảnh mẫu của năm lớp trong DurianLDD</div>
    <div class="two" style="align-items:stretch">
      <div class="box g"><h3>Bộ chính: {link("DurianLDD", DLDD)}</h3><ul><li>4.437 ảnh 224×224, 5 lớp</li><li>Train / val / test: 3.105 / 444 / 888</li><li>Ảnh gần trùng xếp chung một tập</li></ul></div>
      <div class="box"><h3>Bộ kiểm chứng: {link("Mendeley", MEND)}</h3><ul><li>2.474 ảnh, 6 lớp</li><li>Đã loại 121 ảnh gần trùng với bộ chính</li></ul></div>
    </div>''',
           '',
           ['Bộ dữ liệu chính là DurianLDD, gồm 4.437 ảnh kích thước 224×224 thuộc năm lớp: đốm tảo, rầy gây hại, lá khỏe, cháy lá và đốm Phomopsis. Nhãn do chuyên gia nông nghiệp gán, và năm lớp khá cân bằng, lớp ít nhất chiếm 16,5%.',
            'Trong cách chia gốc có 3 cặp ảnh gần như giống hệt nhau, một ảnh nằm ở train và ảnh kia nằm ở test. Nếu giữ nguyên, mô hình được kiểm tra trên ảnh gần như đã có trong tập huấn luyện, gọi là rò rỉ dữ liệu. Nhóm em tìm các cặp này bằng mã băm dHash, gom ảnh gần trùng thành cụm và xếp cả cụm vào cùng một tập. Kết quả là 3.105 ảnh train, 444 ảnh validation và 888 ảnh test. Do dữ liệu không có mã cây nên ảnh của cùng một cây vẫn có thể nằm ở hai tập.',
            'Ảnh được chuẩn hóa theo trung bình và độ lệch chuẩn của ImageNet, vì các mô hình được huấn luyện sẵn trên ImageNet. Ảnh train được lật và xoay tối đa 15 độ.',
            'Bộ thứ hai là Mendeley, chụp tại Bình Phước và Tiền Giang. Ảnh chụp cận một lá và đã được cắt bớt nền về kích thước 400 × 400. Sau khi loại 121 ảnh gần trùng với bộ chính, còn lại 2.474 ảnh. Bộ này chỉ dùng để kiểm chứng.']))

fam = [('s_sach', '<b>Ảnh gốc</b>'), ('s_brightness_dark', 'Tối'), ('s_brightness_bright', 'Quá sáng'), ('s_lowlight', 'Thiếu sáng'), ('s_contrast_low', 'Tương phản thấp'),
       ('s_contrast_high', 'Tương phản cao'), ('s_blur', 'Mờ'), ('s_motion_blur', 'Mờ chuyển động'), ('s_lowres', 'Phân giải thấp'), ('s_noise', 'Nhiễu'),
       ('s_sensor_noise', 'Nhiễu cảm biến'), ('s_jpeg', 'Nén JPEG'), ('s_glare', 'Chói'), ('s_shadow', 'Bóng đổ'), ('s_color_cast', 'Lệch màu')]
SLIDES.append(slide(3, 'Benchmark 14 × 3', 'Benchmark: 14 kiểu suy giảm × 3 mức',
           'Ảnh sạch được biến đổi bằng phép mô phỏng có kiểm soát: <b>14 kiểu × 3 mức = 42 điều kiện</b>.',
           tiles(fam, 8, 'white-space:nowrap;gap:10px;width:100%'),
           f'Thêm <b>4 kiểu</b> từ {link("ImageNet-C", INC)}: độ sáng, nhiễu xung, mờ chuyển động và tuyết. Chỉ dùng để kiểm tra, <b>không dùng khi huấn luyện</b> (RQ4).',
           ['Để đo riêng ảnh hưởng của chất lượng ảnh, nhóm em tạo ảnh suy giảm từ chính ảnh gốc. Có 14 kiểu, mỗi kiểu ba mức nhẹ, vừa và nặng, tổng cộng 42 điều kiện.',
            'Do nội dung lá và nhãn bệnh được giữ nguyên, chênh lệch macro F1 giữa ảnh gốc và ảnh suy giảm có thể quy cho phép biến đổi. Các mức được chọn trên tập validation và cố định trước khi đánh giá trên tập test.',
            'Hạn chế của cách làm này là ảnh suy giảm được mô phỏng, nên chưa chắc phản ánh đúng ảnh suy giảm ngoài thực địa.',
            'Ngoài 14 kiểu trên, nhóm em giữ riêng 4 kiểu từ ImageNet-C, không dùng khi huấn luyện, để trả lời câu hỏi thứ tư.']))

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
           ['Trước khi trình bày kết quả, nhóm em nêu hai độ đo được dùng.',
            'Macro F1 tính F1 riêng cho từng lớp bệnh rồi lấy trung bình. F1 của một lớp là trung bình điều hòa của precision và recall. Precision là tỉ lệ ảnh đúng trong số ảnh được dự đoán thuộc lớp đó, recall là tỉ lệ ảnh của lớp đó được nhận ra. Mỗi lớp có trọng số như nhau nên lớp ít ảnh không bị lấn át.',
            'ECE đo mức độ sai lệch giữa độ tin cậy mô hình báo và tỉ lệ đúng thực tế. Nhóm em chia ảnh thành 15 khoảng đều theo độ tin cậy cao nhất, tính độ lệch giữa tỉ lệ đúng và độ tin cậy trung bình ở mỗi khoảng, rồi lấy trung bình có trọng số theo số ảnh. Ví dụ, nếu 100 ảnh được mô hình tin 90% nhưng chỉ đúng 80 ảnh thì khoảng này lệch 0,10.',
            'ECE càng gần 0 thì độ tin cậy mô hình báo càng đáng tin. Độ đo này chỉ cho biết mức hiệu chỉnh, không thay cho độ chính xác.', 'Ngoài hai độ đo chính, nhóm em dùng ma trận nhầm lẫn để xem mô hình nhầm giữa các lớp nào. Khi so sánh hai phương pháp, nhóm em báo khoảng tin cậy bootstrap 95% của chênh lệch macro F1, và dùng kiểm định McNemar với hiệu chỉnh Holm cho nhiều phép so sánh. Một chênh lệch chỉ được xem là đủ căn cứ khi khoảng tin cậy không chứa 0.']))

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
           ['Theo yêu cầu đồ án, nhóm em nêu cấu hình huấn luyện. Các mô hình dùng hàm mất mát Cross-Entropy, bộ tối ưu AdamW với weight decay 0,01, batch size 32, tốc độ học 2e-4 giảm dần theo cosine. Mô hình được huấn luyện tối đa 30 epoch, dừng sớm sau 7 epoch không cải thiện, và giữ epoch có macro F1 trên validation cao nhất. Ba mô hình huấn luyện lại chạy đủ 30 epoch và chọn epoch theo cả ảnh sạch lẫn ảnh suy giảm mức 2 của validation.',
            'Ô bên phải nêu tiêu chí nhóm em dùng để quyết định một phương pháp có thật sự tốt hơn hay không. Vì chênh lệch nhỏ có thể chỉ do ngẫu nhiên, mỗi mức tăng được kèm khoảng tin cậy 95% tính bằng bootstrap theo ảnh. Khi so sánh trên cùng một mô hình, nhóm em dùng kiểm định McNemar có hiệu chỉnh Holm.',
            'Các mô hình huấn luyện lại được chạy 3 lần với 3 seed. Một chênh lệch chỉ được xem là đủ căn cứ nếu lớn hơn 2,5 lần độ lệch chuẩn giữa các lần chạy.']))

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
           ['Trước khi so sánh hai hướng, nhóm em chọn một mô hình tham chiếu. Năm mô hình đại diện cho năm nhóm kiến trúc, từ HOG kết hợp SVM là phương pháp truyền thống đến Swin-Tiny là Transformer. Bảng bên trái là macro F1 trên 444 ảnh validation.',
            'HOG kết hợp SVM và MobileNetV3-Small thấp hơn rõ rệt nên không xét tiếp. Ba mạng còn lại chênh nhau không quá 0,01 trên ảnh sạch, nên theo quy tắc đã đặt trước, nhóm em chọn mô hình có mức giảm nhỏ nhất khi ảnh suy giảm.',
            'Hình bên phải lấy trung bình 3 lần chạy trên 5 kiểu suy giảm. Swin-Tiny giảm 0,136, thấp hơn ConvNeXt-Tiny với 0,219 và ResNet-50 với 0,260, nên được chọn. Các kết quả sau đều dùng Swin-Tiny.',
            '<i>Nếu thầy hỏi kết quả trên tập test:</i> trên ảnh sạch của test, ba mạng lớn đạt 0,962 đến 0,964, MobileNetV3-Small 0,937 và HOG kết hợp SVM 0,407.']))

SLIDES.append(slide(3, 'TN2 Độ nhạy', 'Thực nghiệm 2. Độ nhạy với ảnh suy giảm',
           '',
           '''    <div class="two" style="grid-template-columns:960px 1fr;gap:50px;align-items:center">
      <div><img class="fig" src="assets/hinh/do_nhay.png" style="width:1011px;max-width:100%;padding:8px" alt="Bản đồ nhiệt mức giảm macro F1 theo kiểu và mức ảnh suy giảm"><div class="cap">Hình 2. Mức giảm macro F1 so với ảnh sạch theo kiểu và mức ảnh suy giảm (test)</div></div>
      <div class="col"><ul><li>Macro F1: ảnh sạch <b>0,962</b> → trung bình 42 điều kiện <b class="r">0,869</b></li><li><b>34/42</b> điều kiện giảm có ý nghĩa thống kê</li><li>Nặng nhất ở mức 3: <b class="r">nén JPEG</b> (0,375), <b class="r">mờ</b> (0,304)</li><li>Lá bị rầy chịu ảnh hưởng lớn nhất: recall còn <b class="r">9%</b> khi ảnh mờ nặng</li></ul></div>
    </div>''',
           '',
           ['Thực nghiệm 2 trả lời câu hỏi thứ nhất. Mỗi ô là mức giảm macro F1 của mô hình tham chiếu so với ảnh sạch, theo từng kiểu và từng mức ảnh suy giảm, trên tập test. Macro F1 giảm từ 0,962 trên ảnh sạch xuống trung bình 0,869, và 34 trên 42 điều kiện giảm có ý nghĩa thống kê theo kiểm định McNemar với hiệu chỉnh Holm.',
            'Ở mức 1, hầu hết kiểu giảm dưới 0,06; ngoại lệ là độ phân giải thấp với 0,100. Mức giảm tăng dần theo mức ảnh suy giảm. Ở mức 3, nén JPEG giảm 0,375 và mờ giảm 0,304 là hai kiểu nặng nhất, trong khi tương phản thấp chỉ giảm 0,011.',
            'Thứ tự các kiểu phụ thuộc vào các mức mà nhóm em đã chọn cho từng kiểu, nên không nên đọc như thứ hạng tuyệt đối.', 'Xét theo lớp, lá bị rầy chịu ảnh hưởng lớn nhất: khi ảnh mờ nặng, tỉ lệ nhận đúng lớp này chỉ còn 9%. Phần lớn ảnh nhận sai bị đoán thành đốm Phomopsis. Một cách giải thích là vết chích nhỏ bị mất khi ảnh mờ, nhưng nhóm em chưa kiểm chứng trực tiếp.']))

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
           ['Cách đơn giản nhất để bù mức giảm là áp dụng cùng một kỹ thuật cho mọi ảnh. Khi tính trung bình trên mọi điều kiện, không kỹ thuật nào hơn rõ rệt so với giữ nguyên ảnh. Kỹ thuật tốt nhất là gamma, chỉ tăng 0,001, còn unsharp mask mạnh làm macro F1 giảm 0,120.',
            'Unsharp mask là phép làm nét: lấy ảnh trừ đi bản làm mờ Gauss của nó để được phần chi tiết và cạnh, rồi cộng phần này trở lại ảnh với hệ số a. Cạnh rõ hơn, nhưng nhiễu cũng bị khuếch đại. Lọc song phương làm mịn ảnh nhưng chỉ trung bình các điểm có màu gần nhau, nên giữ được cạnh.', 'Tuy nhiên, khi xét riêng 33 cặp kỹ thuật và kiểu suy giảm phù hợp về nguyên lý, có 5 cặp được xác nhận là có mức tăng, như trong bảng. Mức tăng lớn nhất là unsharp mask với ảnh độ phân giải thấp, 0,089.',
            'Kết quả này cho thấy một kỹ thuật có thể có ích với ảnh này nhưng gây hại với ảnh khác. Ví dụ, unsharp mask mạnh giúp ảnh mờ nhưng làm macro F1 giảm 0,38 trên ảnh nhiễu vì khuếch đại cả nhiễu, và giảm 0,075 trên ảnh sạch. Đây là lý do nhóm em xây dựng bộ chọn.']))

SLIDES.append(slide(3, 'TN4 Huấn luyện lại', 'Thực nghiệm 4. Huấn luyện lại với augmentation suy giảm',
           '',
           '''    <div class="two" style="grid-template-columns:1200px 1fr;gap:40px;align-items:center">
      <div><img class="fig" src="assets/hinh/theo_muc.png" style="width:1260px;max-width:100%;padding:8px" alt="Macro F1 theo mức ảnh suy giảm của bốn phương pháp thống"><div class="cap">Hình 5. Macro F1 theo mức ảnh suy giảm, trung bình 14 kiểu (test)</div></div>
      <div class="col"><div class="sub">Cách làm</div><ul><li>50% ảnh train bị làm suy giảm theo 14 kiểu</li><li>3 seed</li></ul><div class="sub">Kết quả</div><ul><li>Trung bình 42 điều kiện: <b class="r">+0,070</b></li><li>Mức 3: <b>0,950</b> so với 0,782 khi không xử lý</li></ul></div>
    </div>''',
           '',
           ['Thực nghiệm 4 huấn luyện lại Swin-Tiny với ảnh suy giảm: mỗi ảnh train có 50% khả năng bị làm suy giảm theo một trong 14 kiểu, với mức dao động ngẫu nhiên 10% quanh ba mức, và mô hình được chạy 3 lần. Cấu hình huấn luyện giữ nguyên như mô hình baseline, chỉ khác phần augmentation.', 'Hình này cho thấy macro F1 của từng phương pháp khi mức ảnh suy giảm tăng từ ảnh sạch đến mức 3, lấy trung bình trên 14 kiểu đã thấy.',
            'Trên ảnh sạch bốn phương pháp gần như bằng nhau. Khi mức ảnh suy giảm tăng, để nguyên ảnh giảm nhanh nhất, còn 0,782 ở mức 3. Bộ chọn còn 0,805, TrivialAugment còn 0,896 và augmentation suy giảm còn 0,950.',
            'Tính trung bình trên 42 điều kiện, huấn luyện lại với ảnh suy giảm tăng macro F1 từ 0,898 lên 0,968, tức 0,070. Nhóm em đính chính số liệu giữa kỳ: mức tăng 0,096 đã báo cáo được tính giữa hai mô hình khác cấu hình và chỉ chạy một lần. Khi so trong cùng cấu hình với 3 seed, mức tăng là 0,070.']))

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
           ['Bộ chọn là một tập luật ngưỡng, không phải mô hình học sâu. Với mỗi ảnh, bộ chọn đo ba đặc trưng: mức nhiễu theo phương pháp Immerkær, độ sáng trung bình, và phương sai của hệ số MSCN, là thống kê nền của thuật toán BRISQUE và giảm khi ảnh bị mờ. Sau đó ảnh đi vào Swin-Tiny, mô hình không được huấn luyện lại.',
            'Hình bên trái mô tả hai luật. Ô trái là luật 1: nếu mức nhiễu từ 0,0106 trở lên thì lọc song phương 7×7, trừ khi độ sáng trung bình dưới 0,308, vì vùng tối dễ bị nhầm là nhiễu. Ô phải là luật 2: nếu phương sai MSCN không quá 0,18 thì làm nét bằng unsharp mask, với sigma 1,0 và amount 3,0, trừ khi mức nhiễu lớn hơn 0,0034. Các trường hợp còn lại được giữ nguyên.',
            'Luật nhiễu được xét trước vì làm nét ảnh nhiễu gây hại nặng: trong thí nghiệm, làm nét mạnh khiến macro F1 trên ảnh nhiễu giảm 0,38. Bốn ngưỡng được chọn trên validation để macro F1 trung bình trên 42 điều kiện cao nhất, với ràng buộc macro F1 trên ảnh sạch giảm không quá 0,005, rồi khóa trước khi mở tập test.',
            'Bảng bên phải là ablation trên validation, gồm 444 ảnh với 42 điều kiện: nhóm em bỏ lần lượt từng thành phần rồi đo lại macro F1. Bộ chọn đầy đủ đạt 0,880, cao hơn để nguyên ảnh 0,020. Bỏ luật mờ làm macro F1 giảm 0,014, nên đây là thành phần quan trọng nhất. Bỏ luật nhiễu hoặc bỏ các điều kiện chặn đều giảm khoảng 0,005. Luôn làm nét mạnh cho mọi ảnh làm macro F1 giảm 0,133, cho thấy cần chọn theo từng ảnh. Oracle, tức biết trước kiểu suy giảm, chỉ cao hơn bộ chọn 0,006.',
            'Trên tập test, bộ chọn tăng macro F1 từ 0,869 lên 0,886, tức 0,017, với khoảng tin cậy 95% từ 0,014 đến 0,020, và không làm giảm macro F1 trên ảnh sạch. Mức tăng có ý nghĩa thống kê nhưng nhỏ. Các điều kiện chặn chưa ngăn được mọi trường hợp: ở mức 3 của tương phản thấp và bóng đổ, ảnh vẫn bị nhận nhầm là ảnh mờ nên macro F1 giảm khoảng 0,030. Bộ chọn mất tối đa khoảng 7 mili giây mỗi ảnh.']))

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
           ['Thực nghiệm 6 trả lời phần đầu của câu hỏi thứ tư: các phương pháp hoạt động thế nào với kiểu suy giảm không dùng khi huấn luyện và khi chọn ngưỡng cho bộ chọn.',
            'Nhóm em xuất phát từ 29 kiểu ứng viên trong ImageNet-C và ImageNet-C-bar. Với mỗi kiểu, nhóm em chọn 3 mức sao cho ConvNeXt-Tiny giảm macro F1 gần đúng như ba mức của 14 kiểu đã thấy, và còn 9 kiểu đạt yêu cầu. Bốn kiểu được dành riêng cho tập test, chia trước khi chạy.',
            'Để biết một kiểu gần hay xa với dữ liệu huấn luyện, nhóm em dùng khoảng cách MSD, tức Minimal Sample Distance của Mintun và cộng sự năm 2021. Mỗi phép biến đổi ảnh làm đặc trưng ở lớp cuối của Swin-Tiny dịch đi một đoạn. MSD là khoảng cách nhỏ nhất giữa dịch chuyển do kiểu suy giảm gây ra và dịch chuyển do các mẫu augmentation suy giảm gây ra. MSD càng nhỏ thì kiểu suy giảm càng giống dữ liệu huấn luyện.',
            'Ngưỡng gần và xa là 3,14, bằng MSD lớn nhất của chính 14 kiểu đã thấy khi bỏ từng kiểu ra, do nén JPEG quyết định. Mờ chuyển động 1,29 và nhiễu xung 1,40 là kiểu gần. Độ sáng 2,67 chưa rõ vì khoảng tin cậy của nó chứa ngưỡng. Tuyết 3,77 là kiểu xa.',
            'Bảng bên phải là macro F1 trên tập test, trung bình ba mức. Khi không xử lý, trung bình còn 0,850. Bộ chọn có lợi rõ ở mờ chuyển động, tăng 0,046, vì kiểu này gần với ảnh mờ mà luật làm nét nhắm tới, nhưng làm giảm 0,010 ở nhiễu xung.',
            'So với mô hình baseline huấn luyện lại 0,897, TrivialAugment tăng 0,030 và đủ căn cứ. Augmentation suy giảm tăng 0,024 nhưng chưa vượt ngưỡng, chủ yếu vì ở tuyết macro F1 giảm từ 0,822 xuống 0,783. Tuyết được chọn có chủ đích làm kiểu xa nhất để kiểm tra giới hạn tổng quát hóa. Nếu bỏ tuyết, mức tăng lần lượt là 0,040 và 0,045, nhưng đây là phân tích bổ sung sau khi có kết quả nên chỉ để tham khảo.']))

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
           ['Thực nghiệm 7 trả lời câu hỏi: mức tăng sau khi huấn luyện lại đến từ việc mô hình thấy nhiều kiểu biến đổi nói chung, hay từ việc học đúng các kiểu suy giảm của benchmark.',
            'Nhóm em huấn luyện bốn cách trên cùng Swin-Tiny, cùng cấu hình, đủ 30 epoch và chọn checkpoint theo cùng một quy tắc. Baseline chỉ lật và xoay thông thường. TrivialAugment là augmentation tổng quát: mỗi ảnh được biến đổi bằng một phép chọn ngẫu nhiên, gồm cả phép hình học như xoay, cắt xiên, dịch, lẫn phép đổi sáng, màu và tương phản. Augmentation suy giảm mô phỏng đúng 14 kiểu của benchmark. Ba cách này chạy 3 seed và đo trên tập test. Cách thứ tư là TrivialAugment hình học, chỉ giữ các phép biến đổi hình học (Identity, ShearX, ShearY, TranslateX, TranslateY, Rotate), mới chạy 1 seed.',
            'Phát hiện thứ nhất, TrivialAugment đóng góp phần lớn mức tăng. Trên 14 kiểu đã thấy, baseline đạt 0,898, TrivialAugment 0,943 và augmentation suy giảm 0,968. TrivialAugment tăng 0,045 trên tổng mức tăng 0,070 của augmentation suy giảm, tức 64%. Học đúng kiểu suy giảm thêm 0,025, và chênh lệch này đủ căn cứ.',
            'Phát hiện thứ hai, lợi thế đó không đi sang kiểu chưa thấy. Trên 4 kiểu chưa thấy, TrivialAugment đạt 0,927 và augmentation suy giảm đạt 0,921, hai cách chưa phân biệt được. Vậy học đúng kiểu suy giảm chỉ có thêm lợi thế trên kiểu mô hình đã gặp.',
            'Phát hiện thứ ba, quan trọng nhất cho cách diễn giải. Khi TrivialAugment hình học, macro F1 là 0,884 trên kiểu đã thấy, thấp hơn baseline 0,898, và 0,866 trên kiểu chưa thấy, cũng thấp hơn baseline 0,897. Hiệu này chưa đủ căn cứ kết luận vì chỉ có 1 seed, nhưng nó cho thấy lợi ích của TrivialAugment nhiều khả năng đến từ các phép đổi sáng, màu và tương phản, vốn gần với các kiểu suy giảm của benchmark. Vì vậy không thể nói mô hình được lợi nhờ augmentation nói chung. Lưu ý đây là kết luận có điều kiện, vì biến thể này chưa lặp lại nhiều seed.']))

SLIDES.append(slide(3, 'Đánh giá cuối', 'Đánh giá cuối trên tập test',
           '',
           '''    <img class="fig" src="assets/hinh/sau_he.png" style="width:989px;max-width:100%;padding:8px" alt="Macro F1 của sáu phương pháp trên kiểu đã thấy và chưa thấy">
    <div class="cap">Hình 6. Macro F1 của sáu phương pháp trên tập test (vạch lỗi: độ lệch chuẩn 3 seed)</div>''',
           ['<b>Huấn luyện lại &gt; bộ chọn &gt; không xử lý</b> ở cả kiểu đã thấy và chưa thấy',
            'Huấn luyện lại với augmentation suy giảm còn giảm ECE: <b>0,069 → 0,014</b>'],
           ['Hình này gom kết quả của sáu phương pháp trên tập test. Cột xanh là 14 kiểu suy giảm đã dùng khi huấn luyện, cột cam là 4 kiểu chưa thấy. Ba phương pháp bên trái giữ nguyên mô hình, ba phương pháp bên phải huấn luyện lại với 3 seed.',
            'Trên 14 kiểu đã thấy, thứ tự từ thấp đến cao là: để nguyên ảnh 0,869, bộ chọn 0,886, mô hình huấn luyện lại thường 0,898, TrivialAugment 0,943 và augmentation suy giảm 0,968. Hai mốc 0,869 và 0,898 thuộc hai mô hình khác cấu hình, nên mỗi hướng chỉ so với mốc của riêng nó.',
            'Trên 4 kiểu chưa thấy, thứ tự được giữ nguyên nhưng khoảng cách nhỏ hơn: bộ chọn 0,861, baseline 0,897, TrivialAugment 0,927 và augmentation suy giảm 0,921. Hai phương án huấn luyện lại không phân biệt được với nhau trên nhóm này.',
            'Oracle theo kiểu là mốc nếu biết trước kiểu suy giảm. Mốc này cao hơn bộ chọn rất ít, nên cải thiện bộ chọn theo hướng này bị giới hạn.', 'Ngoài độ chính xác, huấn luyện lại với ảnh suy giảm còn làm ECE giảm từ 0,069 xuống 0,014, tức độ tin cậy mô hình báo sát với tỉ lệ đúng thực tế hơn. Đặt thêm bộ chọn trước mô hình đã huấn luyện lại làm macro F1 giảm 0,002, nên không cần dùng cả hai.']))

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
           ['Phần kiểm chứng gồm hai phép thử trên bộ Mendeley. Bối cảnh của phép thứ nhất: từ thực nghiệm 1 đến 7, ảnh luôn là ảnh DurianLDD bị làm suy giảm nhân tạo, còn lá, vườn, máy chụp và người gán nhãn không đổi. Ngoài thực tế, ảnh có thể vẫn rõ nét nhưng đến từ vườn khác, máy khác và cách chụp khác. Phép thử này trả lời vế sau của câu hỏi thứ tư: mô hình và các phương pháp khắc phục có còn hiệu quả khi ảnh đến từ nguồn khác không.',
            'Trước khi chạy, nhóm em ghi sẵn ba giả thiết chính. Một, mô hình giảm ít nhất 0,10 macro F1. Hai, xử lý ảnh không giúp được, vì ảnh Mendeley không mờ hay nhiễu theo kiểu của benchmark. Ba, TrivialAugment hơn mô hình baseline rõ rệt, vì các phép đổi màu, tương phản và hình học gần với khác biệt giữa hai nguồn ảnh.',
            'Đầu vào là các phương pháp đã khóa trên DurianLDD, không huấn luyện lại, và 1.676 ảnh Mendeley thuộc 4 lớp có ở cả hai bộ. Đầu ra là macro F1, so với validation của DurianLDD trên cùng 4 lớp.',
            'Cả hai cột đều đo trên ảnh không bị làm suy giảm, nên chênh lệch chỉ do đổi nguồn ảnh. Cột xám là macro F1 trên DurianLDD, cột xanh là macro F1 trên Mendeley. Mọi phương pháp đều giảm khoảng 0,21. Mô hình không xử lý giảm từ 0,969 xuống 0,756. Các phương pháp đều nằm trong khoảng 0,75 đến 0,77, và bộ chọn còn giảm thêm 0,007 vì các ngưỡng không còn phù hợp: bộ chọn xử lý 13,1% ảnh Mendeley so với 1,4% trên DurianLDD. Như vậy giả thiết một và hai đúng. Giả thiết ba sai: TrivialAugment chỉ hơn mô hình baseline 0,021 và không ổn định giữa các seed, có seed chỉ đạt 0,726, nên chưa đủ căn cứ.',
            'Ảnh Mendeley chụp cận một lá và đã cắt bớt nền về 400 × 400; biểu hiện bệnh và cách chụp khác DurianLDD, nên mô hình giảm khoảng 0,21. Mức giảm này không do lỗi dữ liệu: khi huấn luyện ngay trên Mendeley, mô hình đạt 0,951 trên ảnh sạch.']))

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
           ['Slide này phân tích vì sao đổi nguồn ảnh làm macro F1 giảm 0,21, mức giảm lớn hơn nhiều so với 0,093 do ảnh suy giảm. Nhóm em lần lượt loại trừ các nguyên nhân đơn giản.',
            'Thứ nhất, không do lỗi dữ liệu. Khi huấn luyện ngay trên Mendeley, mô hình đạt 0,951 trên ảnh sạch.',
            'Thứ hai, không do cách nén ảnh. Ảnh DurianLDD lưu ở 224 × 224, JPEG chất lượng 75, còn ảnh Mendeley là 400 × 400, chất lượng 95. Nhóm em nén lại ảnh Mendeley cho giống hệt DurianLDD rồi đo lại. Mô hình gốc chỉ tăng 0,014, khoảng tin cậy còn chứa 0, còn các mô hình huấn luyện lại giảm thêm 0,02 đến 0,03. Vậy cách nén không giải thích được mức giảm.',
            'Thứ ba, nhóm em làm chiều ngược: huấn luyện trên Mendeley 4 lớp, 3 seed, rồi thử trên DurianLDD. Trong miền đạt 0,989 nhưng trên DurianLDD chỉ còn 0,555, giảm 0,43. Lớp cháy lá chỉ nhận đúng 17 đến 59 phần trăm. Như vậy lệch xảy ra cả hai chiều, không phải chỉ do một bộ kém. Lưu ý chiều ngược chỉ có 1.178 ảnh train nên một phần mức giảm có thể do ít dữ liệu.',
            'Thứ tư, lỗi tập trung ở cặp Phomopsis và cháy lá, nên nhóm em kiểm tra xem hai bộ có gán nhãn mâu thuẫn không. Nhóm em huấn luyện một mô hình trên cả hai bộ, 3 seed, rồi đo trên validation của từng bộ. Mô hình đạt 0,976 trên DurianLDD và 0,985 trên Mendeley, và Phomopsis không còn bị nhầm thành cháy lá, giảm từ 27 phần trăm xuống 0. Như vậy hai bộ nhãn tương thích: một mô hình phân biệt tốt cả hai cùng lúc. Lưu ý validation Mendeley chỉ có 167 ảnh.',
            'Kết luận: macro F1 giảm không phải do dữ liệu, cách nén hay nhãn, mà do mô hình chưa từng thấy nguồn ảnh đó: khác vườn, khác cách chụp, như hình bên phải. Khi có ảnh có nhãn từ nguồn mới để huấn luyện thì khoảng giảm gần như mất hẳn.']))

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
           ['Phép thứ hai kiểm tra kết luận của ba câu hỏi đầu có chỉ đúng riêng trên DurianLDD hay không. Lặp lại toàn bộ quy trình nghĩa là làm lại mọi thực nghiệm chính trên Mendeley, với đủ 6 lớp gốc gồm 2.474 ảnh, chia thành 1.733 ảnh train, 249 ảnh validation và 492 ảnh test.',
            'Nhóm em giữ nguyên mọi cấu hình đã khóa từ DurianLDD. Cụ thể: huấn luyện một mô hình Swin-Tiny mới trên Mendeley, tạo lại 42 điều kiện ảnh suy giảm, thử 4 kỹ thuật xử lý cố định, áp dụng bộ chọn với nguyên các ngưỡng cũ, và huấn luyện lại bằng augmentation suy giảm, TrivialAugment và TrivialAugment hình học, mỗi cách 1 seed. Trước khi chạy, nhóm em ghi sẵn 5 kỳ vọng để đối chiếu.',
            'Hình đặt hai bộ cạnh nhau, mỗi phương pháp giữ cùng một màu, giá trị là macro F1 trung bình 42 điều kiện ảnh suy giảm trên tập test. Thứ tự các phương pháp gần như giống nhau ở hai bộ. Bộ chọn, cột xanh dương, cao hơn không xử lý: 0,886 so với 0,869 trên DurianLDD, 0,882 so với 0,863 trên Mendeley. Augmentation suy giảm, cột xanh lá, cao nhất ở cả hai bộ: 0,968 và 0,947. TrivialAugment, cột cam, đứng thứ hai. TrivialAugment hình học, cột đỏ, không hơn mô hình baseline ở cả hai bộ. Trên Mendeley, mô hình baseline huấn luyện lại trùng với mô hình không xử lý vì chỉ có 1 seed.',
            'Bốn kỳ vọng được lặp lại: thứ tự gây hại của 14 kiểu suy giảm tương tự DurianLDD với hệ số Spearman 0,80; bộ chọn tăng macro F1 mà không làm giảm kết quả trên ảnh sạch; thứ tự augmentation suy giảm, rồi TrivialAugment, rồi mô hình baseline; và TrivialAugment hình học không có lợi. Kỳ vọng còn lại chỉ đúng một phần: không kỹ thuật cố định nào tốt hơn trung bình, nhưng các cặp kỹ thuật có lợi khác với DurianLDD.',
            'Phép kiểm tra này mới chạy một seed, nên mức bằng chứng yếu hơn kết quả trên DurianLDD.']))

SLIDES.append(slide(3, 'Phân tích lỗi', 'Phân tích lỗi bằng Grad-CAM',
           '',
           '''    <div class="two" style="grid-template-columns:660px 1fr;gap:50px;align-items:center">
      <img class="fig" src="assets/img/gradcam.jpg" style="width:660px;margin:0;padding:6px" alt="Grad-CAM trên ba ảnh lá bị rầy">
      <div class="gc" style="height:600px"><div><b style="color:#1f6b2c">Xử lý có ích</b><br>Ảnh phân giải thấp được làm nét, nên mô hình dự đoán đúng trở lại.</div><div><b class="r">Xử lý gây hại</b><br>Ảnh tương phản thấp bị bộ chọn nhận nhầm là ảnh mờ. Sau khi làm nét, vùng chú ý chuyển sang cành cây và dự đoán sai.</div><div><b>Không phục hồi được</b><br>Tương phản quá cao đã xóa mất chi tiết, nên cả hai phương pháp đều dự đoán sai.</div></div>
    </div>''',
           ['48 ca, 4 loại: bộ chọn sửa đúng thì chú ý quay về vùng ảnh sạch (IoU <b>0,44 → 0,61</b>)',
            'Huấn luyện lại giữ chú ý gần ảnh sạch hơn ở <b>7/8</b> nhóm ca'],
           ['Để phân tích lỗi, nhóm em dùng Grad-CAM. Vùng màu đỏ là vùng có ảnh hưởng lớn đến dự đoán. Nhóm em chọn 48 ca từ kết quả trên tập test, chia thành 4 loại: bộ chọn sửa đúng, bộ chọn làm suy giảm, lớp rầy bị đoán nhầm, và huấn luyện lại sửa được. Với mỗi ca, nhóm em so vùng chú ý trên ảnh sạch, ảnh suy giảm và ảnh sau xử lý. Hình bên trái là ba ví dụ.',
            'Ở hàng thứ nhất, ảnh phân giải thấp bị dự đoán sai. Sau khi làm nét, dự đoán đúng trở lại.',
            'Ở hàng thứ hai, ảnh tương phản thấp ban đầu được dự đoán đúng, nhưng bộ chọn nhận nhầm là ảnh mờ và làm nét. Sau đó, vùng chú ý chuyển sang cành phía sau và dự đoán bị sai.',
            'Ở hàng thứ ba, tương phản quá cao làm mất chi tiết, và cả bộ chọn lẫn mô hình huấn luyện lại đều dự đoán sai.',
            'Để đo mức thay đổi, nhóm em dùng IoU giữa vùng chú ý trên ảnh suy giảm và trên ảnh sạch, càng cao thì càng giống ảnh sạch. Khi bộ chọn sửa đúng, IoU tăng từ 0,44 lên 0,61, tức vùng chú ý quay về gần ảnh sạch. Khi bộ chọn làm suy giảm, cả 6 ca đều do làm nét mạnh, và vùng chú ý bị kéo ra mép ảnh. Mô hình huấn luyện lại giữ vùng chú ý gần ảnh sạch hơn mô hình gốc ở 7 trên 8 nhóm ca. Với lớp rầy bị đoán nhầm, nhóm em chưa xác nhận được nguyên nhân là chú ý lệch ra mép, vì ngay trên ảnh sạch vùng chú ý đã lệch.',
            'Mỗi loại chỉ có 6 ca, chọn theo kết quả đúng sai, nên không đại diện cho toàn bộ tập test. Grad-CAM cũng chỉ định vị ở mức thô, nên nhóm em chỉ đọc xu hướng chung, không dùng để kết luận về nguyên nhân.']))

SLIDES.append(slide(4, 'Kết luận', 'Kết luận: trả lời bốn câu hỏi nghiên cứu',
           '',
           '''    <div class="rqgrid"><div class="rqc"><div class="rqq"><b>RQ1</b> Khi chất lượng ảnh suy giảm, kết quả phân loại bị ảnh hưởng ở mức độ nào?</div><div class="rqa"><ul><li>Macro F1 giảm từ 0,962 xuống 0,869 (<b>−0,093</b>)</li><li>Nặng nhất ở mức 3: <b>JPEG</b> −0,375 và <b>mờ</b> −0,304</li><li>Lớp <b>rầy</b> chịu ảnh hưởng lớn nhất: recall còn <b>9%</b> khi mờ nặng</li></ul></div></div><div class="rqc"><div class="rqq"><b>RQ2</b> Để khắc phục, xử lý ảnh hay huấn luyện lại mô hình hiệu quả hơn?</div><div class="rqa"><ul><li><b>Huấn luyện lại</b> tăng <b>+0,070</b>, hiệu quả hơn khoảng <b>4 lần</b></li><li>Xử lý ảnh chỉ tăng <b>+0,017</b> (biết trước kiểu suy giảm: +0,020)</li></ul></div></div><div class="rqc"><div class="rqq"><b>RQ3</b> Chọn kỹ thuật theo từng ảnh có hơn dùng một kỹ thuật cho mọi ảnh không?</div><div class="rqa"><ul><li><b>Có</b>: bộ chọn tăng <b>+0,017</b> (KTC 0,014–0,020)</li><li>Kỹ thuật cố định tốt nhất chỉ tăng <b>+0,001</b></li><li>Chỉ <b>5/33</b> cặp (kỹ thuật × kiểu suy giảm) có lợi</li><li>Mức tăng nhỏ: <b>1,7</b> điểm phần trăm</li></ul></div></div><div class="rqc"><div class="rqq"><b>RQ4</b> Kết quả có còn đúng với kiểu suy giảm mới hoặc ảnh từ nguồn khác không?</div><div class="rqa"><ul><li><b>Kiểu mới: còn đúng</b> (0,921–0,927 so với 0,897)</li><li><b>Bộ thứ hai: 4/5 kết luận lặp lại</b> (độ nhạy, bộ chọn, huấn luyện lại, TrivialAugment hình học); khác ở cặp kỹ thuật có lợi</li><li><b>Nguồn ảnh khác: không</b> (giảm 0,21); cần thêm ảnh có nhãn của nguồn mới</li></ul></div></div></div>''',
           ['Ảnh suy giảm làm giảm macro F1, <b>huấn luyện lại</b> khắc phục tốt nhất; <b>đổi nguồn ảnh</b> cần thêm ảnh có nhãn từ nguồn mới'],
           ['Nhóm em quay lại bốn câu hỏi nghiên cứu đã đặt ra ở đầu bài, và trả lời theo thứ tự.',
            'Câu hỏi thứ nhất là ảnh hưởng của suy giảm chất lượng ảnh đến việc phân loại. Macro F1 giảm từ 0,962 xuống 0,869, tức giảm 0,093, và 34 trên 42 điều kiện giảm có ý nghĩa thống kê. Mức giảm không đều: nén JPEG và mờ gây hại nặng nhất, còn lớp rầy bị ảnh hưởng nhiều nhất do có ít ảnh và dấu hiệu nhỏ.',
            'Câu hỏi thứ hai so sánh hai hướng khắc phục. Huấn luyện lại bằng ảnh suy giảm tăng 0,070, trong khi xử lý ảnh chỉ tăng khoảng 0,017, và ngay cả khi biết trước kiểu suy giảm cũng chỉ tăng 0,020. Điều này cho thấy vấn đề nằm ở cách mô hình học, chứ không chỉ ở chất lượng ảnh đầu vào.',
            'Câu hỏi thứ ba hỏi trong hướng xử lý ảnh, chọn kỹ thuật theo từng ảnh có tốt hơn một kỹ thuật cố định hay không. Câu trả lời là có. Bộ chọn tăng 0,017 và có ý nghĩa thống kê, còn kỹ thuật cố định tốt nhất chỉ tăng 0,001. Lý do là mỗi kỹ thuật chỉ có lợi với một số ít kiểu suy giảm, cụ thể 5 trên 33 cặp, nên phải chọn đúng chỗ. Tuy vậy mức tăng này nhỏ.',
            'Câu hỏi thứ tư kiểm tra tính tổng quát. Với kiểu suy giảm chưa từng thấy, các kết luận vẫn đúng: huấn luyện lại đạt 0,921 đến 0,927 so với 0,897 của mô hình baseline. Khi lặp lại toàn bộ quy trình trên bộ Mendeley, 4 trong 5 kỳ vọng ghi trước được lặp lại. Ngược lại, khi đổi nguồn ảnh, macro F1 giảm 0,21 và không phương pháp xử lý ảnh hay augmentation nào khắc phục được. Chỉ khi thêm ảnh có nhãn của nguồn mới vào huấn luyện, macro F1 trên nguồn đó mới lên 0,985 mà không mất điểm trên DurianLDD.']))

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
           ['Slide này tóm tắt những gì kết quả cho thấy, cùng với hạn chế và hướng phát triển.',
            'Về kết quả: xử lý ảnh cổ điển chỉ tăng 0,017, và lợi ích rõ nhất là làm nét với ảnh mờ. Huấn luyện lại bằng ảnh suy giảm tăng 0,070, và mức tăng này giữ được trên các kiểu suy giảm chưa từng thấy. Đổi nguồn ảnh làm macro F1 giảm 0,21, lớn hơn mức giảm 0,093 do ảnh suy giảm. Khi lặp lại trên bộ dữ liệu thứ hai, 4 trong 5 kỳ vọng ghi trước được lặp lại.',
            'Về hạn chế: mức tăng của bộ chọn còn nhỏ, và đổi nguồn ảnh chỉ khắc phục được khi có thêm ảnh có nhãn của nguồn mới, chưa có cách nào không cần dữ liệu mới. Ảnh suy giảm đều là mô phỏng, một số phép đo mới chạy một seed, và các cách khắc phục mới thử trên Swin-Tiny.',
            'Hướng phát triển là thu thập ảnh thực địa có ghi thông tin vườn và thiết bị chụp, hiệu chỉnh bộ chọn theo từng nguồn ảnh, kết hợp hai cách huấn luyện lại, và thử thêm kiến trúc khác.']))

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
           ['Đây là các tài liệu chính được nhắc đến trong phần trình bày, gồm hai bộ dữ liệu, mô hình Swin Transformer, TrivialAugment, bộ chuẩn ImageNet-C và hai nghiên cứu liên quan. Danh sách đầy đủ nằm trong báo cáo.']))

SLIDES.append(cover('Cảm ơn', 'Kết thúc', '''  <div class="thanks">
    <div>Cảm ơn thầy và các bạn đã lắng nghe</div>
    <p>Nhóm 6: Vũ Thị Ngọc Mai, Lê Hoàng Thái<br>Mã nguồn: github.com/meo225/durian-leaf-disease-robustness</p>
  </div>''',
           ['Phần trình bày của nhóm em đến đây là hết. Em cảm ơn thầy và các bạn đã lắng nghe. Nhóm em mong nhận được câu hỏi và góp ý.',
            '<b>Câu hỏi có thể gặp:</b>',
            '<b>Vì sao xử lý ảnh có mức tăng thấp?</b> Một kỹ thuật có lợi cho kiểu suy giảm này có thể gây hại cho kiểu khác. Ngay cả khi biết trước kiểu suy giảm, mức tăng cũng chỉ khoảng 0,02.',
            '<b>Vì sao không so trực tiếp 0,968 với 0,869?</b> Hai mô hình có cấu hình huấn luyện khác nhau. Mốc so sánh đúng của huấn luyện lại là 0,898.',
            '<b>Tập test có được dùng nhiều lần không?</b> Có. Trước lần đánh giá cuối, tập test đã được mở khi đo độ nhạy và khảo sát các kỹ thuật xử lý. Các lần mở được ghi ở manifests/SPLIT_PROTOCOL.md, mục 3.4. Mô hình và các ngưỡng được chọn trên validation, nhưng nhóm em không xem tập test là hoàn toàn mới.',
            '<b>Tập test có ảnh hưởng đến thiết kế bộ chọn không?</b> Có một phần. Danh sách kỹ thuật đưa vào bộ chọn dựa trên kết quả khảo sát ở tập test, còn các ngưỡng chỉ được chọn trên validation. Khi lặp lại trên Mendeley với cùng luật và ngưỡng, bộ chọn vẫn tăng 0,020.',
            '<b>Swin-Tiny có được chọn từ đầu không?</b> Không. Mô hình tham chiếu ban đầu là ConvNeXt-Tiny. Swin-Tiny được bổ sung sau, khi nhóm em đã có kết quả test của ConvNeXt-Tiny. Quyết định đổi chỉ dựa trên số liệu validation với 3 lần chạy.',
            '<b>Vì sao dùng ảnh tuyết?</b> Các kiểu này lấy từ bộ chuẩn có sẵn và được phân vào nhóm test theo một quy tắc cố định trước khi xem kết quả, để tránh chọn kiểu có lợi. Hạn chế là quy tắc đó không xét mức phù hợp với điều kiện vườn sầu riêng.']))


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
    return match.group(0) + (f'\n  <div class="who">{who}</div>' if who else '')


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
