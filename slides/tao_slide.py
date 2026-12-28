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

SLIDES.append(slide(0, 'Đặt vấn đề', 'Đặt vấn đề',
           ['Mô hình thường được huấn luyện trên <b>ảnh rõ nét</b>',
            'Ảnh chụp ngoài vườn có thể bị <b>mờ, thiếu sáng, nhiễu</b>, khiến mô hình <b>dễ nhận diện sai</b>'],
           tiles([('s_sach', '<b>Ảnh rõ</b>'), ('s_blur', 'Mờ'), ('s_lowlight', 'Thiếu sáng'), ('s_noise', 'Nhiễu')], 4, 'gap:30px;width:1500px;margin:0 auto'),
           [f'{link("Xiang và cộng sự (2026)", XIANG)}: ResNet-50 giảm từ <b>99,73%</b> trên ảnh phòng thí nghiệm còn <b class="r">32,05%</b> trên ảnh thực địa',
            'Đồ án <b>đo ảnh hưởng của chất lượng ảnh</b> và <b>so sánh các cách khắc phục</b>'],
           ['Bốn ảnh trên slide là cùng một chiếc lá. Ảnh đầu là ảnh gốc, ba ảnh còn lại được mô phỏng mờ, thiếu sáng và nhiễu. Đây là những lỗi có thể gặp khi chụp bằng điện thoại ngoài vườn, và chúng làm dấu hiệu bệnh khó quan sát hơn.',
            'Các mô hình phân loại bệnh lá thường được đánh giá trên ảnh cùng nguồn với ảnh huấn luyện, nên điểm số chưa phản ánh đầy đủ điều kiện sử dụng thực tế. Nghiên cứu của Xiang và cộng sự, đăng trên Frontiers in Plant Science năm 2026, đánh giá các mô hình phân loại bệnh cây khi đổi nguồn ảnh. Độ chính xác của ResNet-50 giảm từ 99,73% trên bộ PlantVillage, chụp trong phòng thí nghiệm, xuống 32,05% trên bộ PlantDoc, chụp ngoài thực địa.',
            'Kết quả đó phản ánh việc thay đổi nguồn ảnh nói chung, không riêng chất lượng ảnh. Vì vậy, nhóm em tách hai yếu tố này ra để đo riêng trên lá sầu riêng. Kết quả của Xiang và cộng sự cũng là cơ sở cho câu hỏi thứ tư về đổi nguồn ảnh.']))

RQS = qs = [('RQ1', 'Khi chất lượng ảnh suy giảm, kết quả phân loại bệnh lá sầu riêng bị <b>ảnh hưởng ở mức độ nào</b>?'),
      ('RQ2', 'Để khắc phục ảnh hưởng đó, <b>xử lý ảnh</b> hay <b>huấn luyện lại</b> mô hình mang lại hiệu quả cao hơn?'),
      ('RQ3', 'Trong hướng xử lý ảnh, chọn kỹ thuật <b>theo từng ảnh</b> có hiệu quả hơn dùng một kỹ thuật cho mọi ảnh không?'),
      ('RQ4', 'Các kết quả trên có còn đúng khi gặp <b>kiểu ảnh hỏng mới</b> hoặc ảnh từ <b>nguồn khác</b> không?')]
SLIDES.append(slide(0, 'Nghiên cứu liên quan', 'Nghiên cứu liên quan',
           [f'{link("<b>DurianLSNet (2026)</b>", DLDD)}: mô hình nhẹ đạt độ chính xác <b>93,82%</b> trên tập kiểm tra của chính bộ ảnh đã dùng để huấn luyện, một ca sai được ghi nhận do <b>thiếu sáng</b>',
            f'{link("<b>ImageNet-C (2019)</b>", INC)}: <b>15 kiểu</b> suy giảm, mỗi kiểu <b>5 mức</b>, trên ảnh tự nhiên<span class="use">Mẫu thiết kế bộ ảnh hỏng theo kiểu và mức; 4 kiểu được dùng làm kiểm tra chưa học</span>',
            f'{link("<b>Pei và cộng sự (2018)</b>", PEI)}: suy giảm ảnh làm giảm độ chính xác của CNN, <b>huấn luyện trên ảnh suy giảm</b> hiệu quả hơn chỉ xử lý ảnh<span class="use">Gợi ý so sánh hai hướng khắc phục: xử lý ảnh và huấn luyện lại mô hình</span>'],
           '    <div class="gap"><b>Khoảng trống:</b> các xu hướng trên chủ yếu được xác lập với ảnh tự nhiên. Với bệnh lá sầu riêng, nơi dấu hiệu bệnh nhỏ và khó phân biệt, cần kiểm tra lại:<ul><li><b>Mức ảnh hưởng</b> của từng kiểu và mức suy giảm đến từng lớp bệnh</li><li><b>Hiệu quả tương đối</b> của xử lý ảnh và huấn luyện lại, so trong cùng một giao thức</li></ul></div>', '',
           ['Nhóm em điểm lại ba nghiên cứu và cho biết mỗi nghiên cứu đóng góp gì cho đồ án.',
            'DurianLSNet là một mô hình nhẹ, gồm khoảng 1,2 triệu tham số, nhận diện 5 lớp bệnh lá sầu riêng trên bộ ảnh 4.437 ảnh. Mô hình đạt độ chính xác 93,82% trên tập kiểm tra tách từ chính bộ ảnh đó, tức cùng nguồn với ảnh huấn luyện. Bài cũng mô tả một ca nhận diện sai do thiếu sáng. Bộ ảnh này là dữ liệu chính của nhóm em.',
            'ImageNet-C gồm 15 kiểu suy giảm, mỗi kiểu 5 mức, xây dựng trên ảnh tự nhiên. Nhóm em lấy cách thiết kế theo kiểu và mức này để dựng bộ ảnh hỏng cho lá sầu riêng, và dùng 4 kiểu từ bộ này làm kiểm tra chưa học.',
            'Pei và cộng sự nghiên cứu ảnh hưởng của suy giảm ảnh đến CNN và thấy huấn luyện trên ảnh suy giảm hiệu quả hơn chỉ xử lý ảnh. Đây là cơ sở cho việc nhóm em so sánh hai hướng khắc phục.',
            'Các nghiên cứu này chủ yếu được thực hiện trên ảnh tự nhiên hoặc ảnh cùng nguồn. Với lá sầu riêng, nơi dấu hiệu bệnh nhỏ như vết rầy chích, nhóm em kiểm tra lại các xu hướng đó và so hai hướng khắc phục trong cùng một giao thức.']))

SLIDES.append(slide(0, 'Câu hỏi nghiên cứu', 'Câu hỏi nghiên cứu',
           '',
           '    <div class="qs" style="font-size:44px;gap:44px 24px;grid-template-columns:190px 1fr">' + ''.join(f'<b>{a}</b><span>{b}</span>' for a, b in qs) + '</div>', '',
           ['Từ khoảng trống đó, đồ án đặt ra bốn câu hỏi nghiên cứu.',
            'Câu thứ nhất đo mức ảnh hưởng của chất lượng ảnh. Câu thứ hai so sánh xử lý ảnh với huấn luyện lại. Câu thứ ba xét riêng hướng xử lý ảnh, xem việc chọn kỹ thuật theo từng ảnh có hơn dùng một kỹ thuật cố định hay không.',
            'Câu thứ tư được bổ sung sau giữa kỳ, nhằm kiểm tra các kết quả trên với kiểu ảnh hỏng chưa học và với một nguồn ảnh khác.']))

SLIDES.append(slide(1, 'Dữ liệu', 'Dữ liệu thực nghiệm',
           'Hai bộ ảnh lá sầu riêng tại Việt Nam, lấy từ <b>hai nguồn khác nhau</b>.',
           f'''    <img class="fig" src="assets/img/nam_lop.jpg" style="width:1330px" alt="Ảnh mẫu của năm lớp trong DurianLDD">
    <div class="two" style="align-items:stretch">
      <div class="box g"><h3>Bộ dữ liệu chính: {link("DurianLDD", DLDD)}</h3>4.437 ảnh, 5 lớp như hình trên.<br>Train 3.105, validation 444, test 888.</div>
      <div class="box"><h3>Bộ kiểm chứng: {link("Mendeley", MEND)}</h3>2.474 ảnh, 6 lớp.<br>Đã loại 121 ảnh gần trùng với bộ chính.</div>
    </div>''',
           'Ảnh gần trùng luôn nằm chung một tập để <b>tránh rò rỉ dữ liệu</b>.',
           ['Bộ dữ liệu chính là DurianLDD, gồm 4.437 ảnh thuộc năm lớp: đốm tảo, rầy gây hại, lá khỏe, cháy lá và đốm Phomopsis.',
            'Khi kiểm tra dữ liệu, nhóm em phát hiện cách chia gốc có 3 cặp ảnh gần trùng nằm ở hai tập khác nhau. Số lượng này nhỏ, nhưng để tránh rò rỉ dữ liệu, nhóm em gom ảnh gần trùng thành cụm và chia lại theo cụm. Bộ dữ liệu không có mã cây, nên nhóm em chưa loại trừ được trường hợp ảnh của cùng một cây nằm ở hai tập.',
            'Bộ thứ hai là Mendeley, chụp tại Bình Phước và Tiền Giang, đã được tách nền. Sau khi loại 121 ảnh gần trùng với bộ chính, còn lại 2.474 ảnh. Bộ này chỉ dùng cho câu hỏi thứ tư.']))

fam = [('s_sach', '<b>Ảnh gốc</b>'), ('s_brightness_dark', 'Tối'), ('s_brightness_bright', 'Quá sáng'), ('s_lowlight', 'Thiếu sáng'), ('s_contrast_low', 'Tương phản thấp'),
       ('s_contrast_high', 'Tương phản cao'), ('s_blur', 'Mờ'), ('s_motion_blur', 'Mờ chuyển động'), ('s_lowres', 'Phân giải thấp'), ('s_noise', 'Nhiễu'),
       ('s_sensor_noise', 'Nhiễu cảm biến'), ('s_jpeg', 'Nén JPEG'), ('s_glare', 'Chói'), ('s_shadow', 'Bóng đổ'), ('s_color_cast', 'Lệch màu')]
SLIDES.append(slide(1, '42 điều kiện ảnh hỏng', 'Tạo ảnh hỏng có kiểm soát: 14 kiểu × 3 mức',
           'Ảnh sạch được biến đổi bằng phép mô phỏng có kiểm soát: <b>14 kiểu × 3 mức = 42 điều kiện</b>.',
           tiles(fam, 8, 'font-size:27px;width:1640px;margin:0 auto'),
           f'Thêm <b>4 kiểu</b> từ {link("ImageNet-C", INC)}: độ sáng, nhiễu xung, mờ chuyển động và tuyết. Chỉ dùng để kiểm tra, <b>không dùng khi huấn luyện</b> (RQ4).',
           ['Để đo riêng ảnh hưởng của chất lượng ảnh, nhóm em tạo ảnh hỏng từ chính ảnh gốc. Có 14 kiểu, mỗi kiểu ba mức nhẹ, vừa và nặng, tổng cộng 42 điều kiện.',
            'Do nội dung lá và nhãn bệnh được giữ nguyên, chênh lệch điểm giữa ảnh gốc và ảnh hỏng có thể quy cho phép biến đổi. Các mức được chọn trên tập validation và cố định trước khi đánh giá trên tập test.',
            'Hạn chế của cách làm này là ảnh hỏng được mô phỏng, nên chưa chắc phản ánh đúng ảnh hỏng ngoài thực địa.',
            'Ngoài 14 kiểu trên, nhóm em giữ riêng 4 kiểu từ ImageNet-C, không dùng khi huấn luyện, để trả lời câu hỏi thứ tư.']))

SLIDES.append(slide(2, 'Phương pháp nghiên cứu', 'Phương pháp nghiên cứu',
           '',
           quy_trinh(),
           '',
           ['Đây là phương pháp nghiên cứu của đồ án, đọc từ trái sang phải. Các nhãn RQ cho biết mỗi câu hỏi được trả lời ở bước nào.',
            'Từ bộ DurianLDD, nhóm em gom các ảnh gần trùng rồi chia thành tập train, validation và test. Tiếp theo, nhóm em tạo 42 điều kiện ảnh hỏng để đo mức ảnh hưởng.',
            'Sau đó quy trình tách thành hai nhánh. Nhánh trên là xử lý ảnh: bộ chọn xử lý từng ảnh rồi đưa vào mô hình giữ nguyên. Nhánh dưới là huấn luyện lại mô hình bằng TrivialAugment hoặc tăng cường suy giảm.',
            'Hai nhánh được đánh giá trên cùng 888 ảnh test. Độ đo chính là macro F1, tức trung bình F1 của năm lớp, nên mỗi lớp có trọng số như nhau. Độ đo phụ là ECE, cho biết độ tin cậy của mô hình có sát với tỉ lệ dự đoán đúng hay không. Bước cuối kiểm chứng kết quả với kiểu ảnh hỏng chưa học và với một nguồn ảnh khác.']))

SLIDES.append(slide(2, 'Độ đo đánh giá', 'Độ đo đánh giá: macro F1 và ECE',
           'Hai độ đo được dùng xuyên suốt phần kết quả.',
           '''    <div class="two" style="grid-template-columns:1fr 1fr;gap:40px;align-items:stretch">
      <div class="box"><h3>Macro F1: độ chính xác theo từng lớp bệnh</h3>
        <div class="fm">F1<sub>c</sub> = 2 · P<sub>c</sub> · R<sub>c</sub> / (P<sub>c</sub> + R<sub>c</sub>)<br>Macro F1 = (F1<sub>1</sub> + … + F1<sub>5</sub>) / 5</div>
        <ul><li><b>P</b>: trong số ảnh đoán là lớp c, bao nhiêu ảnh đúng</li><li><b>R</b>: trong số ảnh thật sự thuộc lớp c, bao nhiêu ảnh được nhận ra</li><li><b>Ví dụ</b>: F1 của 5 lớp là 0,97; 0,95; 0,98; 0,96; 0,94 thì macro F1 = 0,96</li></ul></div>
      <div class="box"><h3>ECE: độ tin cậy của mô hình có sát thực tế không</h3>
        <div class="fm">ECE = Σ<sub>b</sub> (n<sub>b</sub> / N) · | đúng<sub>b</sub> − tin cậy<sub>b</sub> |</div>
        <ul><li>Chia ảnh thành <b>15 nhóm</b> theo độ tin cậy cao nhất của mô hình; n<sub>b</sub> là số ảnh của nhóm</li><li><b>Ví dụ</b>: 100 ảnh mô hình tin 90%, nhưng chỉ đúng 80 ảnh thì nhóm này lệch |0,80 − 0,90| = <b class="r">0,10</b></li><li>ECE là trung bình có trọng số của độ lệch ở các nhóm</li></ul></div>
    </div>''',
           ['<b>Macro F1</b> càng gần 1 càng tốt, mỗi lớp có trọng số như nhau',
            '<b>ECE</b> càng gần 0 càng tốt: mô hình tin bao nhiêu thì đúng chừng đó'],
           ['Trước khi trình bày kết quả, nhóm em nêu hai độ đo được dùng.',
            'Macro F1 tính F1 riêng cho từng lớp bệnh rồi lấy trung bình. F1 của một lớp là trung bình điều hòa của precision và recall. Precision là tỉ lệ ảnh đúng trong số ảnh được dự đoán thuộc lớp đó, recall là tỉ lệ ảnh của lớp đó được nhận ra. Mỗi lớp có trọng số như nhau nên lớp ít ảnh không bị lấn át.',
            'ECE đo mức độ sai lệch giữa độ tin cậy mô hình báo và tỉ lệ đúng thực tế. Nhóm em chia ảnh thành 15 khoảng đều theo độ tin cậy cao nhất, tính độ lệch giữa tỉ lệ đúng và độ tin cậy trung bình ở mỗi khoảng, rồi lấy trung bình có trọng số theo số ảnh. Ví dụ, nếu 100 ảnh được mô hình tin 90% nhưng chỉ đúng 80 ảnh thì khoảng này lệch 0,10.',
            'ECE càng gần 0 thì độ tin cậy mô hình báo càng đáng tin. Độ đo này chỉ cho biết mức hiệu chỉnh, không thay cho độ chính xác.']))

SLIDES.append(slide(2, 'Mô hình tham chiếu', 'Lựa chọn mô hình tham chiếu',
           ['Trên ảnh sạch, ba kiến trúc có <b>F1 tương đương</b>',
            'Tiêu chí chọn là <b>mức suy giảm khi ảnh bị hỏng</b>'],
           '''    <table class="kt"><tr><th>Mô hình</th><th style="width:330px">F1 trên ảnh sạch</th><th style="width:900px">Mức giảm F1 khi ảnh hỏng (càng thấp càng tốt)</th></tr>
''' + ''.join(f'      <tr{h}><td>{a}</td><td>{f}</td><td><div class="bars" style="display:block"><div class="v"><i class="{c}" style="width:{w * 2300:.0f}px"></i><b>{t}</b></div></div></td></tr>\n'
              for a, f, w, t, c, h in ((link('Swin-Tiny', SWIN), '0,962', .136, '0,136', '', ' class="hot"'), ('ConvNeXt-Tiny', '0,964', .219, '0,219', 'gray', ''), ('ResNet-50', '0,964', .260, '0,260', 'gray', ''))) + '''    </table>
    <div class="note">Ảnh sạch: tập test. Mức giảm: tập validation, 5 kiểu ảnh hỏng, trung bình 3 lần chạy.</div>''',
           ['<b>Swin-Tiny</b> có mức giảm thấp nhất nên được chọn',
            'MobileNetV3-Small (0,937) và HOG + SVM (0,407) thấp hơn ngay trên ảnh sạch'],
           ['Trước khi so sánh hai hướng, nhóm em chọn một mô hình tham chiếu.',
            'Trên ảnh sạch của tập test, ba mạng đạt từ 0,962 đến 0,964. Khoảng tin cậy của chúng chồng lên nhau, nên không xếp hạng được bằng tiêu chí này.',
            'Do đó, nhóm em xét thêm mức giảm trên 5 kiểu ảnh hỏng, đo trên validation và lấy trung bình 3 lần chạy. Swin-Tiny giảm 0,136, thấp hơn ConvNeXt-Tiny với 0,219 và ResNet-50 với 0,260, nên được chọn.',
            'MobileNetV3-Small và HOG kết hợp SVM có điểm trên ảnh sạch thấp hơn nên không được chọn. Các kết quả tiếp theo đều dùng kiến trúc Swin-Tiny.']))

SLIDES.append(slide(2, 'Hai hướng tiếp cận', 'Hai hướng tiếp cận: xử lý ảnh và huấn luyện lại mô hình',
           '',
           hai_huong(),
           '',
           ['Nhóm em so sánh hai hướng khắc phục, khác nhau ở vị trí can thiệp.',
            'Ở hướng thứ nhất, ảnh hỏng được bộ chọn xử lý trước khi phân loại. Mô hình được giữ nguyên, trọng số không thay đổi.',
            'Ở hướng thứ hai, phép biến đổi được áp dụng lên ảnh huấn luyện và mô hình được huấn luyện lại, nên trọng số thay đổi, thể hiện bằng mũi tên vòng trên sơ đồ. Khi dự đoán, ảnh hỏng được đưa thẳng vào mô hình.',
            'Hướng thứ hai có hai phương án. TrivialAugment chọn ngẫu nhiên một phép biến đổi tổng quát cho mỗi ảnh. Tăng cường suy giảm dùng chính 14 kiểu ảnh hỏng vừa trình bày.']))

SLIDES.append(slide(2, 'Bộ chọn', 'Bộ chọn xử lý ảnh dựa trên luật ngưỡng',
           '',
           '''    <table class="kt sel"><tr><th style="width:170px">Luật</th><th>Điều kiện chính</th><th>Điều kiện chặn xử lý nhầm</th><th>Cách xử lý</th></tr>
      <tr><td><b>1. Nhiễu</b></td><td>mức nhiễu <b>≥ 0,0106</b></td><td>độ sáng trung bình <b>≥ 0,308</b></td><td>lọc song phương<br><small>d = 7, σ màu 30, σ không gian 5</small></td></tr>
      <tr><td><b>2. Mờ</b></td><td>phương sai MSCN <b>≤ 0,180</b></td><td>mức nhiễu <b>≤ 0,0034</b></td><td>unsharp mask<br><small>σ = 1,0, amount = 3,0</small></td></tr>
      <tr><td><b>3. Còn lại</b></td><td colspan="2">không thỏa luật nào</td><td>giữ nguyên ảnh</td></tr></table>
    <div class="two" style="grid-template-columns:1fr 1fr;gap:50px;align-items:start;margin-top:0">
      <div><div class="sub">Ba đặc trưng đo trên ảnh chưa xử lý</div><ul><li><b>Mức nhiễu</b>: ước lượng theo Immerkær (1996)</li><li><b>Độ sáng trung bình</b>: trung bình độ sáng, trong khoảng 0 đến 1</li><li><b>Phương sai MSCN</b>: thống kê nền của BRISQUE, giảm khi ảnh mờ</li></ul></div>
      <div><div class="sub">Cách chọn ngưỡng</div><ul><li>Luật xét theo thứ tự, luật đầu tiên khớp thì áp dụng</li><li>Bốn ngưỡng chọn trên validation để macro F1 trung bình cao nhất, ảnh sạch giảm không quá 0,005</li><li>Ngưỡng khóa trước khi mở tập test</li></ul></div>
    </div>''',
           ['<b class="r">Áp dụng sai kỹ thuật làm giảm chất lượng ảnh:</b> làm nét ảnh nhiễu sẽ khuếch đại nhiễu',
            'Do đó, luật về <b>nhiễu được xét trước</b>'],
           ['Bộ chọn là một tập luật ngưỡng, không phải mô hình học sâu. Với mỗi ảnh, bộ chọn đo ba đặc trưng: mức nhiễu theo phương pháp Immerkær, độ sáng trung bình, và phương sai của hệ số MSCN, là thống kê nền của thuật toán BRISQUE và giảm khi ảnh bị mờ.',
            'Luật được xét theo thứ tự. Luật nhiễu: nếu mức nhiễu từ 0,0106 trở lên và độ sáng trung bình từ 0,308 trở lên thì lọc song phương. Luật mờ: nếu phương sai MSCN không quá 0,180 và mức nhiễu không quá 0,0034 thì làm nét bằng unsharp mask. Các trường hợp còn lại được giữ nguyên. Điều kiện thứ hai của mỗi luật là điều kiện chặn, nhằm hạn chế xử lý nhầm.',
            'Luật nhiễu được xét trước vì làm nét ảnh nhiễu gây hại nặng: trong thí nghiệm, làm nét mạnh khiến macro F1 trên ảnh nhiễu giảm 0,38.',
            'Bốn ngưỡng được chọn trên tập validation để macro F1 trung bình trên 42 điều kiện cao nhất, với ràng buộc điểm trên ảnh sạch giảm không quá 0,005, rồi khóa trước khi mở tập test. Cách chọn này nên được đọc cùng lưu ý rằng validation đã được dùng cả để chọn cấu hình xử lý và để chọn ngưỡng.',
            'Trong quá trình hiệu chỉnh, hai cấu hình xử lý còn lại là unsharp nhẹ và lọc song phương hẹp không còn được luật nào chọn.']))

SLIDES.append(slide(3, 'RQ1: ảnh hưởng của chất lượng ảnh', 'Ảnh hưởng của chất lượng ảnh đến kết quả phân loại',
           ['Macro F1 trung bình trên 42 điều kiện: 0,962 → <b class="r">0,869</b>',
            '<b>34/42</b> điều kiện giảm có ý nghĩa thống kê'],
           '''    <div class="two" style="grid-template-columns:1160px 1fr;gap:60px;align-items:center">
      <div class="col"><div class="sub">Mức giảm macro F1 ở mức nặng: 5 kiểu ảnh hưởng nhiều nhất và kiểu ít nhất</div>''' + bars(
               [('Nén JPEG', .375, '0,375', 'neg'), ('Mờ', .304, '0,304', 'neg'), ('Quá sáng', .259, '0,259', 'neg'), ('Mờ chuyển động', .204, '0,204', 'neg'), ('Nhiễu', .196, '0,196', 'neg'), ('Tương phản thấp', .011, '0,011', 'gray')], 1750, 300, 'gon') + '''</div>
      <div><div class="big xxl r" style="margin-bottom:0">9%</div>là tỉ lệ nhận đúng lá bị rầy (recall) khi ảnh mờ nặng</div>
    </div>''',
           'Lá bị rầy <b>chịu ảnh hưởng lớn nhất</b>; một giải thích khả dĩ là chi tiết nhỏ bị mất khi ảnh mờ (chưa kiểm chứng).',
           ['Với câu hỏi thứ nhất, macro F1 trung bình trên 42 điều kiện là 0,869, giảm 0,093 so với 0,962 trên ảnh sạch. Có 34 trên 42 điều kiện giảm có ý nghĩa thống kê, theo kiểm định McNemar với hiệu chỉnh Holm.',
            'Mức giảm khác nhau giữa các kiểu. Ở mức nặng, nén JPEG giảm nhiều nhất với 0,375, tiếp theo là mờ với 0,304. Tương phản thấp chỉ giảm 0,011 và không có ý nghĩa thống kê. Thứ tự này phụ thuộc vào các mức mà nhóm em đã chọn cho từng kiểu.',
            'Xét theo lớp, lá bị rầy chịu ảnh hưởng lớn nhất khi ảnh mờ. Ở mức mờ nặng, tỉ lệ nhận ra lớp này giảm từ khoảng 97% còn 9%. Một cách giải thích hợp lý là vết chích nhỏ bị mất chi tiết khi ảnh mờ, nhưng nhóm em chưa kiểm chứng trực tiếp nguyên nhân này.'], 'RQ1'))

SLIDES.append(slide(3, 'Nhầm lẫn theo lớp', 'Ảnh hỏng làm mô hình nhầm lớp bệnh nào',
           ['Hàng thật, cột dự đoán: <b>càng đậm ở đường chéo càng đúng</b>',
            'Lá bị rầy và đốm tảo giảm nhiều nhất; lá khỏe gần như không đổi'],
           '''    <img class="fig" src="assets/img/cm_top.png" style="width:1060px;padding:8px" alt="Ma trận nhầm lẫn trên ảnh sạch và trên 42 điều kiện ảnh hỏng">''',
           ['Tỉ lệ đúng của lá bị rầy giảm từ 97% xuống 79%, của đốm tảo từ 92% xuống 80%',
            'Phần lớn lỗi rơi vào <b>Phomopsis</b>: 13% ảnh đốm tảo và 9% ảnh bị rầy bị phân loại nhầm thành lớp này'],
           ['Hình này bổ sung cho câu hỏi thứ nhất bằng cách chỉ ra mô hình nhầm lớp nào. Bên trái là ảnh sạch, bên phải là gộp cả 42 điều kiện ảnh hỏng, mỗi hàng là lớp thật và mỗi cột là lớp được dự đoán.',
            'Lá khỏe và lá cháy gần như không đổi, lần lượt 98% còn 97% và 96% còn 89%. Lá bị rầy giảm từ 97% còn 79%, đốm tảo từ 92% còn 80%.',
            'Phần lớn lỗi dồn về lớp Phomopsis: 13% ảnh đốm tảo và 9% ảnh bị rầy bị đoán nhầm thành lớp này. Đây là mô tả kết quả, nhóm em chưa kiểm chứng nguyên nhân, ví dụ vì sao Phomopsis là lớp bị nhầm vào nhiều nhất.',
            'Số liệu lấy từ tập test với một lần chạy của mô hình tham chiếu.']))

SLIDES.append(slide(3, 'RQ3: hiệu quả của bộ chọn', 'Hiệu quả của bộ chọn xử lý theo từng ảnh',
           'Ba cách xử lý ảnh được so với việc để nguyên ảnh, trên cùng mô hình tham chiếu.',
           '''    <div class="gain">
      <div class="gr"><span>Một kỹ thuật cố định (gamma)</span><div class="v"><i style="width:14px"></i>+0,001 <small>không khác biệt có ý nghĩa so với để nguyên ảnh</small></div></div>
      <div class="gr hot"><span><b>Bộ chọn theo từng ảnh</b></span><div class="v"><div class="bw"><i style="width:238px"></i><u style="left:196px;width:84px"></u></div><span class="r">+0,017</span> <small>đoạn đen: khoảng tin cậy 95%, 0,014 đến 0,020</small></div></div>
      <div class="gr"><span>Mốc lý tưởng (biết trước kiểu ảnh hỏng)</span><div class="v"><i style="width:280px"></i>+0,020 <small>không áp dụng được trong thực tế</small></div></div>
    </div>
    <div class="note">Mức tăng macro F1 so với để nguyên ảnh (0,869), trung bình 42 điều kiện, tập test. Khoảng tin cậy 95% tính bằng bootstrap theo ảnh; khoảng không chứa 0 thì mức tăng có ý nghĩa thống kê.</div>''',
           ['Bộ chọn đạt khoảng <b>86%</b> mức cải thiện của mốc lý tưởng, rõ nhất với ảnh mờ và nhiễu',
            'Phân loại nhầm ảnh bóng đổ hoặc tương phản thấp thành ảnh mờ làm macro F1 <b>giảm khoảng 0,01</b>'],
           ['Với câu hỏi thứ ba, nhóm em so sánh ba cách xử lý ảnh trên cùng mô hình tham chiếu.',
            'Khi áp dụng một kỹ thuật cho mọi ảnh, gamma cho kết quả cao nhất nhưng chỉ tăng 0,001, chưa phân biệt được với việc để nguyên ảnh.',
            'Bộ chọn tăng 0,017, với khoảng tin cậy 95% từ 0,014 đến 0,020, và không làm giảm điểm trên ảnh sạch. Mức tăng này có ý nghĩa thống kê nhưng nhỏ.',
            'Để có mốc so sánh, nhóm em xét trường hợp biết trước kiểu ảnh hỏng và luôn chọn cách xử lý tốt nhất cho kiểu đó. Mốc này tăng 0,020, nên bộ chọn đạt khoảng 86% mức tăng của mốc.',
            'Bộ chọn cũng có trường hợp sai. Một số ảnh bóng đổ hoặc tương phản thấp bị nhận nhầm là ảnh mờ, khiến điểm ở các kiểu này giảm khoảng 0,01.',
            '<i>Nếu thầy hỏi đây có phải giới hạn tuyệt đối không:</i> không. Nếu dùng nhãn thật để chọn cách tốt nhất cho từng ảnh, macro F1 đạt 0,925. Mốc này không triển khai được vì cần biết trước đáp án, nhưng cho thấy về lý thuyết vẫn còn khả năng cải thiện.'], 'RQ3'))

SLIDES.append(slide(3, 'RQ2: so sánh hai hướng', 'So sánh hiệu quả của huấn luyện lại và xử lý ảnh',
           'Mức tăng của huấn luyện lại cao gấp khoảng <b>2,6 đến 4 lần</b> bộ chọn.',
           '    ' + bars([('Tăng cường suy giảm', .070, '<span class="r">+0,070</span> <small>0,898 → 0,968</small>', ''), ('TrivialAugment', .045, '+0,045 <small>0,898 → 0,943</small>', ''),
                       ('Bộ chọn (xử lý ảnh)', .017, '+0,017 <small>0,869 → 0,886</small>', 'gray')], 12500, 430, 'xl') + '''
    <div class="note">Trung bình 42 điều kiện, tập test. Mỗi hướng so với mô hình gốc của riêng nó; huấn luyện lại lấy trung bình 3 lần chạy.</div>''',
           ['Hiệu quả cao nhất khi <b>huấn luyện đúng các kiểu ảnh hỏng</b> sẽ gặp lúc kiểm tra',
            'Hiệu chỉnh số liệu giữa kỳ: +0,096 thành <b>+0,070</b> khi so sánh trong cùng cấu hình huấn luyện'],
           ['Với câu hỏi thứ hai, cả hai phương án huấn luyện lại đều có mức tăng lớn hơn bộ chọn. TrivialAugment tăng 0,045, tăng cường suy giảm tăng 0,070, còn bộ chọn tăng 0,017.',
            'Mỗi phương án huấn luyện lại được chạy 3 lần. Nhóm em chỉ kết luận khi chênh lệch lớn hơn 2,5 lần độ lệch chuẩn giữa các lần chạy, và cả hai mức tăng đều đạt điều kiện này.',
            'Kết quả của tăng cường suy giảm được đo trên chính 14 kiểu đã dùng khi huấn luyện, nên đây là điều kiện thuận lợi cho phương án này. Trường hợp kiểu ảnh hỏng chưa học được trình bày ở slide sau.',
            'Nhóm em đính chính một số liệu giữa kỳ. Mức tăng 0,096 đã báo cáo được tính giữa hai mô hình khác cấu hình huấn luyện, và chỉ chạy một lần. Khi so sánh trong cùng cấu hình với 3 lần chạy, mức tăng là 0,070.',
            '<i>Nếu thầy hỏi vì sao có hai mốc 0,898 và 0,869:</i> đó là hai mô hình Swin-Tiny khác cấu hình huấn luyện, nên mỗi phương pháp chỉ được so với mốc của chính nó.'], 'RQ2'))

SLIDES.append(slide(3, 'Tổng hợp các hệ thống', 'Tổng hợp sáu hệ thống trên kiểu ảnh hỏng đã học và chưa học',
           'Macro F1 trên tập test. Huấn luyện lại lấy trung bình 3 lần chạy, khoảng ngang là độ lệch chuẩn.',
           '''    <img class="fig" src="assets/img/he_thong.png" style="width:1380px;padding:8px" alt="Macro F1 của sáu hệ thống trên 14 họ đã thấy và 4 họ chưa thấy">''',
           ['Thứ tự được duy trì ở cả hai nhóm: <b>huấn luyện lại &gt; bộ chọn &gt; để nguyên ảnh</b>',
            'Trên 4 kiểu chưa học, khoảng cách <b>thu hẹp</b>: 0,921 đến 0,927 so với 0,861 của bộ chọn',
            'Giữa tăng cường suy giảm và TrivialAugment <b>chưa có khác biệt có ý nghĩa</b>'],
           ['Hình này gom lại kết quả của câu hỏi thứ hai và phần đầu của câu hỏi thứ tư. Bên trái là 14 kiểu ảnh hỏng đã dùng khi huấn luyện, bên phải là 4 kiểu chưa học.',
            'Trên 14 kiểu đã học, thứ tự từ thấp đến cao là: để nguyên ảnh 0,869, bộ chọn 0,886, mô hình huấn luyện lại thường 0,898, TrivialAugment 0,943 và tăng cường suy giảm 0,968. Hai mốc 0,869 và 0,898 thuộc hai mô hình khác cấu hình, nên mỗi hướng chỉ so với mốc của riêng nó.',
            'Trên 4 kiểu chưa học, thứ tự được giữ nguyên nhưng khoảng cách nhỏ hơn: bộ chọn 0,861, baseline 0,897, TrivialAugment 0,927 và tăng cường suy giảm 0,921. Hai phương án huấn luyện lại không phân biệt được với nhau trên nhóm này.',
            'Vòng tròn rỗng là mốc cận trên nếu biết trước họ ảnh hỏng. Mốc này cao hơn bộ chọn rất ít, nên cải thiện bộ chọn theo hướng này bị giới hạn.']))

SLIDES.append(slide(3, 'RQ4: kiểu ảnh hỏng mới', 'Khả năng tổng quát hóa với kiểu ảnh hỏng chưa học',
           'Thử nghiệm trên <b>4 kiểu ảnh hỏng</b> mà mô hình chưa từng học.',
           '''    <div class="two" style="grid-template-columns:1080px 1fr;align-items:center;gap:40px">
      <table class="kt"><tr><th style="width:420px">Mức tăng macro F1</th><th>TrivialAugment</th><th>Tăng cường suy giảm</th></tr>
      <tr><td>14 kiểu đã học</td><td>+0,045</td><td>+0,070</td></tr>
      <tr class="hot"><td>4 kiểu chưa học</td><td>+0,030</td><td>+0,024 *</td></tr>
      <tr><td>Loại kiểu tuyết</td><td>+0,040</td><td>+0,045</td></tr></table>
  ''' + tiles([('u_brightness', 'Độ sáng'), ('u_impulse', 'Nhiễu xung'), ('u_motion', 'Mờ chuyển động'), ('u_snow', '<span class="r">Tuyết</span>')], 2, 'gap:10px 14px;width:360px;margin:0 auto;font-size:26px') + '''
    </div>
    <div class="note">* Chưa đủ bằng chứng thống kê để kết luận mức tăng. Dòng cuối là phân tích bổ sung sau khi đã có kết quả (post hoc).</div>''',
           ['Mức tăng <b>nhỏ hơn</b> so với các kiểu đã học',
            '<b>Tuyết</b> làm giảm điểm nhiều nhất, và không phải điều kiện thực tế ở vườn sầu riêng'],
           ['Phần đầu của câu hỏi thứ tư xét 4 kiểu ảnh hỏng không có trong tăng cường suy giảm: độ sáng, nhiễu xung, mờ chuyển động và tuyết, lấy từ ImageNet-C.',
            'Mức tăng giảm xuống ở cả hai phương án. TrivialAugment tăng 0,030 và đạt ngưỡng kết luận. Tăng cường suy giảm tăng 0,024 nhưng chưa đạt ngưỡng, nên nhóm em chưa kết luận phương án này có hiệu quả trên cả 4 kiểu.',
            'Khi xét từng kiểu, ảnh tuyết có kết quả thấp nhất. Nếu bỏ tuyết, mức tăng lần lượt là 0,040 và 0,045. Đây là phân tích bổ sung sau khi đã có kết quả, không nằm trong kế hoạch ban đầu, nên chỉ có giá trị tham khảo. Kết quả chính vẫn là kết quả trên đủ 4 kiểu.',
            'Riêng bộ chọn chỉ có lợi rõ với mờ chuyển động, tăng 0,046, và làm giảm 0,010 với nhiễu xung.'], 'RQ4'))

SLIDES.append(slide(3, 'RQ4: nguồn ảnh khác', 'Khả năng tổng quát hóa sang nguồn ảnh khác',
           'Mô hình học từ DurianLDD, đánh giá trực tiếp trên ảnh Mendeley với <b>4 lớp chung</b>.',
           '''    <div class="two" style="grid-template-columns:600px 1fr;gap:70px;align-items:center">
      <div><div class="hot" style="padding:10px 22px"><div class="big xxl" style="margin-bottom:0;font-size:110px">0,969<br><span class="r">→ 0,756</span></div></div><div style="margin-top:22px">macro F1 của mô hình gốc</div></div>
      <div class="col"><div class="sub">Macro F1 trên Mendeley: các phương pháp đều trong khoảng 0,75 đến 0,77</div>''' + bars(
               [('Để nguyên ảnh', .756, '0,756', 'gray'), ('Bộ chọn', .748, '0,748', 'gray'), ('Huấn luyện thông thường', .749, '0,749', 'gray'), ('TrivialAugment', .770, '0,770', 'gray'), ('Tăng cường suy giảm', .764, '0,764', 'gray')], 700, 470, 'gon') + '''</div>
    </div>''',
           ['<b>Chưa phương pháp nào</b> khắc phục được sự chênh lệch giữa hai nguồn ảnh',
            'Khi lặp lại toàn bộ quy trình trên Mendeley, thứ tự các phương pháp được giữ nguyên và <b>4/5 kỳ vọng</b> ghi trước được tái lập'],
           ['Phần thứ hai của câu hỏi này xét nguồn ảnh khác. Mô hình huấn luyện trên DurianLDD được đánh giá trực tiếp trên 1.676 ảnh Mendeley thuộc 4 lớp chung.',
            'Macro F1 của mô hình tham chiếu là 0,756, so với 0,969 trên validation của DurianLDD với cùng 4 lớp. Mức giảm này gồm cả ảnh hưởng của việc ảnh Mendeley đã được tách nền, và nhóm em chưa tách riêng được hai yếu tố.',
            'Không phương án nào khắc phục được mức giảm. Bộ chọn làm điểm giảm thêm 0,007, cho thấy các ngưỡng không còn phù hợp với nguồn ảnh mới. Hai phương án huấn luyện lại cao hơn mô hình huấn luyện thường 0,016 và 0,021, nhưng chưa đủ căn cứ kết luận.',
            'Nhóm em cũng huấn luyện và đánh giá lại toàn bộ quy trình trên Mendeley với 5 kỳ vọng ghi trước. Bốn kỳ vọng được lặp lại, kỳ vọng còn lại chỉ đúng một phần. Thứ tự các phương pháp giữ nguyên, nhưng phép kiểm tra này mới chạy một lần, nên mức độ bằng chứng yếu hơn kết quả trên DurianLDD.'], 'RQ4'))

SLIDES.append(slide(4, 'Phân tích lỗi', 'Phân tích lỗi bằng Grad-CAM',
           ['<b>Vùng đỏ</b> là vùng ảnh hưởng nhiều đến dự đoán',
            'Ba ví dụ đều là lá bị rầy, ảnh hỏng ở mức nặng'],
           '''    <div class="two" style="grid-template-columns:690px 1fr;gap:60px">
      <img class="fig" src="assets/img/gradcam.jpg" style="width:690px;margin:0;padding:6px" alt="Grad-CAM trên ba ảnh lá bị rầy">
      <div class="gc"><div><b style="color:#1f6b2c">Xử lý có ích</b><br>Ảnh phân giải thấp được làm nét, nên mô hình dự đoán đúng trở lại.</div><div><b class="r">Xử lý gây hại</b><br>Ảnh tương phản thấp bị bộ chọn nhận nhầm là ảnh mờ. Sau khi làm nét, vùng chú ý chuyển sang cành cây và dự đoán sai.</div><div><b>Không phục hồi được</b><br>Tương phản quá cao đã xóa mất chi tiết, nên cả hai phương pháp đều dự đoán sai.</div></div>
    </div>''', '',
           ['Để phân tích các trường hợp bộ chọn xử lý đúng và sai, nhóm em dùng Grad-CAM. Vùng màu đỏ là vùng có ảnh hưởng lớn đến dự đoán.',
            'Ở hàng thứ nhất, ảnh phân giải thấp bị dự đoán sai. Sau khi làm nét, dự đoán đúng trở lại.',
            'Ở hàng thứ hai, ảnh tương phản thấp ban đầu được dự đoán đúng, nhưng bộ chọn nhận nhầm là ảnh mờ và làm nét. Sau đó, vùng chú ý chuyển sang cành phía sau và dự đoán bị sai.',
            'Ở hàng thứ ba, tương phản quá cao làm mất chi tiết, và cả bộ chọn lẫn mô hình huấn luyện lại đều dự đoán sai.',
            'Ba ví dụ này được chọn để minh họa, không đại diện cho toàn bộ tập test. Grad-CAM cũng chỉ định vị ở mức thô, nên nhóm em không dùng để kết luận về nguyên nhân.']))

SLIDES.append(slide(5, 'Kết luận', 'Kết luận và hướng phát triển',
           'Khuyến nghị: <b>ưu tiên huấn luyện lại mô hình</b> khi có điều kiện.',
           '''    <div class="qs sm"><b>RQ1</b><span>Ảnh hỏng làm macro F1 giảm trung bình <b>0,093</b>, nặng nhất là nén JPEG và mờ.</span><b>RQ2</b><span>Huấn luyện lại tăng <b>0,070</b>, cao hơn đáng kể so với xử lý ảnh (0,017).</span><b>RQ3</b><span>Chọn cách xử lý theo từng ảnh hiệu quả hơn kỹ thuật cố định, nhưng mức tăng chỉ <b>khoảng 0,02</b>.</span><b>RQ4</b><span>Huấn luyện lại vẫn có ích với kiểu ảnh hỏng mới, nhưng <b class="r">chưa cải thiện được</b> khi đổi nguồn ảnh.</span></div>
    <div class="two" style="align-items:stretch"><div class="box"><h3>Hạn chế</h3><ul><li>Ảnh hỏng đều được mô phỏng</li><li>Các phương pháp khắc phục mới được thử trên Swin-Tiny</li></ul></div><div class="box g"><h3>Hướng phát triển</h3><ul><li>Thu thập ảnh thực địa</li><li>Kết hợp hai phương pháp huấn luyện lại</li></ul></div></div>''', '',
           ['Tóm lại, ảnh hỏng làm macro F1 giảm trung bình 0,093. Huấn luyện lại có mức tăng cao nhất là 0,070, lớn hơn mức 0,017 của bộ chọn.',
            'Khi có thể huấn luyện lại, nhóm em đề xuất chọn hướng này. Nếu biết trước kiểu ảnh hỏng, tăng cường suy giảm là phương án phù hợp. Nếu không biết trước, TrivialAugment có căn cứ hơn, vì mức tăng trên các kiểu chưa học đã đạt ngưỡng kết luận.',
            'Khi phải giữ nguyên mô hình, bộ chọn là phương án có chi phí thấp, thêm tối đa khoảng 7 mili giây mỗi ảnh. Tuy nhiên, mức tăng nhỏ và các ngưỡng cần được hiệu chỉnh lại khi đổi nguồn ảnh.',
            'Đồ án có ba hạn chế chính. Ảnh hỏng đều là mô phỏng. Mô hình tham chiếu, bộ chọn và phép kiểm tra trên Mendeley mới chạy một lần. Các phương án khắc phục mới được thử trên Swin-Tiny. Ngoài ra, mức giảm khi đổi nguồn ảnh vẫn chưa được khắc phục.',
            'Hướng phát triển là thu thập ảnh thực địa có ghi thông tin vườn, cây và thiết bị chụp, đồng thời thử kết hợp hai phương án huấn luyện lại.']))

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
            '<b>Vì sao xử lý ảnh có mức tăng thấp?</b> Một kỹ thuật có lợi cho kiểu ảnh hỏng này có thể gây hại cho kiểu khác. Ngay cả khi biết trước kiểu ảnh hỏng, mức tăng cũng chỉ khoảng 0,02.',
            '<b>Vì sao không so trực tiếp 0,968 với 0,869?</b> Hai mô hình có cấu hình huấn luyện khác nhau. Mốc so sánh đúng của huấn luyện lại là 0,898.',
            '<b>Tập test có được dùng nhiều lần không?</b> Có. Trước lần đánh giá cuối, tập test đã được mở khi đo độ nhạy và khảo sát các kỹ thuật xử lý. Các lần mở được ghi ở manifests/SPLIT_PROTOCOL.md, mục 3.4. Mô hình và các ngưỡng được chọn trên validation, nhưng nhóm em không xem tập test là hoàn toàn mới.',
            '<b>Tập test có ảnh hưởng đến thiết kế bộ chọn không?</b> Có một phần. Danh sách kỹ thuật đưa vào bộ chọn dựa trên kết quả khảo sát ở tập test, còn các ngưỡng chỉ được chọn trên validation. Khi lặp lại trên Mendeley với cùng luật và ngưỡng, bộ chọn vẫn tăng 0,020.',
            '<b>Swin-Tiny có được chọn từ đầu không?</b> Không. Mô hình tham chiếu ban đầu là ConvNeXt-Tiny. Swin-Tiny được bổ sung sau, khi nhóm em đã có kết quả test của ConvNeXt-Tiny. Quyết định đổi chỉ dựa trên số liệu validation với 3 lần chạy.',
            '<b>Vì sao dùng ảnh tuyết?</b> Các kiểu này lấy từ bộ chuẩn có sẵn và được phân vào nhóm test theo một quy tắc cố định trước khi xem kết quả, để tránh chọn kiểu có lợi. Hạn chế là quy tắc đó không xét mức phù hợp với điều kiện vườn sầu riêng.']))


def build():
    slides = ''.join(f'<!-- {number} -->\n{content}' for number, content in enumerate(SLIDES, 1))
    return (HERE / 'khung.html').read_text(encoding='utf-8').replace('{{SLIDES}}', slides)


if __name__ == '__main__':
    (HERE / 'index.html').write_text(build(), encoding='utf-8', newline='\n')
    print(f'{len(SLIDES)} slide')
