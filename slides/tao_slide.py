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


def slide(section, toc, title, lead, body, end, notes, rq='', cls=''):
    """Một slide nội dung: tiêu đề, câu dẫn, phần chính, câu chốt. `section` là số thứ tự mục trên thanh điều hướng, `toc` là tên ngắn ở mục lục."""
    badge = f'<span class="rq">{rq}</span>' if rq else ''
    if rq:  # slide của một câu hỏi nghiên cứu: tiêu đề là nguyên văn câu hỏi
        title = re.sub('<[^>]+>', '', dict(RQS)[rq])
    end = f'    <div class="end">{points(end)}</div>\n' if end else ''
    lead_html = f'    <div class="lead">{points(lead)}</div>\n' if lead else ''
    return f'''<section class="slide" data-sec="{section}" data-title="{toc}">
  <div class="body k{' ' + cls if cls else ''}">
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
             'Nhóm em là nhóm 6, gồm Ngọc Mai và Hoàng Thái.'],
            ['Hôm nay nhóm em xin trình bày đề tài về ảnh hưởng của chất lượng ảnh đến việc nhận diện bệnh trên lá sầu riêng.',
             'Nói ngắn gọn, nhóm em muốn biết khi ảnh chụp bị kém đi thì mô hình nhận diện sai đến mức nào, và nên khắc phục bằng cách nào: sửa ảnh trước khi đưa vào mô hình, hay dạy lại chính mô hình.']]))

SLIDES.append(slide(0, 'Giới thiệu bài toán', 'Giới thiệu bài toán',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 1.25fr;gap:28px;align-items:stretch">
        <div class="box"><h3>Bối cảnh</h3><ul><li>Mô hình thường được huấn luyện và đánh giá trên <b>ảnh rõ nét</b></li><li>Ảnh chụp ngoài vườn có thể bị <b>mờ, thiếu sáng, nhiễu, nén</b> nên mô hình dễ nhận diện sai</li></ul></div>
        <div class="box g"><h3>Định nghĩa bài toán</h3><ul><li><b>Đầu vào</b>: ảnh màu lá sầu riêng 224×224 (sạch hoặc đã suy giảm)</li><li><b>Đầu ra</b>: một trong 5 lớp bên dưới</li><li><b>Mục tiêu</b>: đo mức giảm khi ảnh suy giảm và so sánh các cách khắc phục</li></ul></div>
    </div>
    <div class="intro-pics">''' + tiles([('s_sach', '<b>Ảnh rõ</b>'), ('s_blur', 'Mờ'), ('s_lowlight', 'Thiếu sáng'), ('s_noise', 'Nhiễu')], 2, 'gap:6px 10px') + '''<div class="sep"></div><img class="lop" src="assets/img/nam_lop.jpg" alt="Năm lớp"></div>''',
           [f'{link("Quantifying the reliability gap in cross-domain plant disease classification (2026)", XIANG)}: ResNet-50 phân loại <b>21 lớp bệnh trên nhiều loại cây</b> như cà chua, ngô, khoai tây, giảm từ <b>99,73%</b> trên ảnh phòng thí nghiệm còn <b class="r">32,05%</b> trên ảnh thực địa'],
           [['Đầu tiên là bối cảnh bài toán.',
             'Hầu hết các mô hình phân loại bệnh lá hiện nay được huấn luyện và đánh giá trên ảnh rõ nét.',
             'Nhưng khi đem ra vườn thì khác, ảnh chụp có thể bị mờ, thiếu sáng, nhiễu hoặc bị nén, và lúc đó dấu hiệu bệnh khó nhìn hơn nhiều.'],
            ['Một nghiên cứu năm 2026 có tên “Quantifying the reliability gap in cross-domain plant disease classification” cho thấy rõ vấn đề này.',
             'Nhóm tác giả huấn luyện ResNet-50 trên PlantVillage, rồi đem thử trên hai loại ảnh: ảnh phòng thí nghiệm của chính PlantVillage, và ảnh ngoài thực địa của PlantDoc.',
             'Trong phòng thí nghiệm, mô hình đạt 99,73%, nhưng ra ngoài thực địa thì chỉ còn 32,05%.',
             'Tuy nhiên, độ tin cậy trung bình, tức MSP, xác suất lớn nhất mà mô hình gán cho lớp nó chọn, vẫn khoảng 79,76%, nghĩa là mô hình sai nhiều nhưng vẫn rất tự tin.'],
            ['Vì vậy, nhóm em định nghĩa bài toán như sau.',
             'Đầu vào là một ảnh màu lá sầu riêng kích thước 224×224, có thể là ảnh sạch hoặc ảnh đã bị làm suy giảm.',
             'Đầu ra là một trong năm lớp của bộ dữ liệu: đốm tảo, rầy gây hại, lá khỏe, cháy lá và đốm Phomopsis.',
             'Và mục tiêu là đo xem macro F1 giảm bao nhiêu khi ảnh suy giảm, rồi so sánh các cách khắc phục với nhau.']]))

RQS = qs = [('RQ1', 'Khi chất lượng ảnh suy giảm, kết quả phân loại bệnh lá sầu riêng bị <b>ảnh hưởng ở mức độ nào</b>?'),
      ('RQ2', 'Để khắc phục ảnh hưởng đó, <b>xử lý ảnh</b> hay <b>huấn luyện lại</b> mô hình mang lại hiệu quả cao hơn?'),
      ('RQ3', 'Trong hướng xử lý ảnh, chọn kỹ thuật <b>theo từng ảnh</b> có hiệu quả hơn dùng một kỹ thuật cho mọi ảnh không?'),
      ('RQ4', 'Các kết quả trên có còn đúng khi gặp <b>kiểu suy giảm mới</b> hoặc ảnh từ <b>nguồn khác</b> không?')]
SLIDES.append(slide(0, 'Nghiên cứu liên quan', 'Nghiên cứu liên quan',
           [f'{link("<b>DurianLSNet (2026)</b>", DLDD)}: mô hình nhẹ đạt độ chính xác <b>93,82%</b> trên tập kiểm tra của chính bộ ảnh đã dùng để huấn luyện, một ca sai được ghi nhận do <b>thiếu sáng</b>',
            f'{link("<b>ImageNet-C (2019)</b>", INC)}: <b>15 kiểu</b> suy giảm, mỗi kiểu <b>5 mức</b>, trên ảnh tự nhiên<span class="use">Mẫu thiết kế bộ ảnh suy giảm theo kiểu và mức; 4 kiểu được dùng làm kiểm tra kiểu chưa thấy</span>',
            f'{link("<b>Effects of image degradations to CNN-based image classification (2018)</b>", PEI)}: suy giảm ảnh làm giảm độ chính xác của CNN, <b>huấn luyện trên ảnh suy giảm</b> hiệu quả hơn chỉ xử lý ảnh<span class="use">Gợi ý so sánh hai hướng khắc phục: xử lý ảnh và huấn luyện lại mô hình</span>'],
           '    <div class="gap"><b>Khoảng trống:</b> các xu hướng trên chủ yếu được xác lập với ảnh tự nhiên. Với bệnh lá sầu riêng, nơi dấu hiệu bệnh nhỏ và khó phân biệt, cần kiểm tra lại:<ul><li><b>Mức ảnh hưởng</b> của từng kiểu và mức suy giảm đến từng lớp bệnh</li><li><b>Hiệu quả tương đối</b> của xử lý ảnh và huấn luyện lại, so trong cùng một giao thức</li></ul></div>', '',
           [['Kế thừa kết luận đó, nhóm em thử nghiệm trên bộ dữ liệu lá sầu riêng.',
             'Và để thiết kế thí nghiệm, nhóm em dựa vào ba nghiên cứu chính.'],
            ['Nghiên cứu đầu tiên là DurianLSNet, một mô hình nhẹ nhận diện 5 lớp bệnh, và bộ ảnh của nghiên cứu này cũng chính là bộ dữ liệu chính của nhóm em.',
             'Mô hình đạt 93,82%, nhưng con số đó được đo trên tập kiểm tra tách ra từ chính bộ ảnh dùng để huấn luyện.',
             'Đáng chú ý là bài báo có ghi nhận một ca đoán sai do thiếu sáng, tức là chất lượng ảnh đã bắt đầu gây vấn đề.'],
            ['Nghiên cứu thứ hai là ImageNet-C, gồm 15 kiểu suy giảm, mỗi kiểu 5 mức, trên ảnh tự nhiên.',
             'Nhóm em mượn cách thiết kế theo kiểu và theo mức này để dựng bộ ảnh suy giảm cho lá sầu riêng.',
             'Ngoài ra, nhóm em giữ riêng 4 kiểu của bộ này để kiểm tra xem mô hình xử lý thế nào với kiểu chưa từng gặp.'],
            ['Còn nghiên cứu thứ ba là “Effects of image degradations to CNN-based image classification”, năm 2018.',
             'Nghiên cứu này cho thấy huấn luyện trên ảnh suy giảm hiệu quả hơn so với chỉ xử lý ảnh.',
             'Chính vì vậy, nhóm em đặt hai hướng khắc phục này cạnh nhau để so sánh trực tiếp.'],
            ['Tuy nhiên, các xu hướng trên chủ yếu được rút ra từ ảnh tự nhiên.',
             'Với lá sầu riêng, dấu hiệu bệnh nhỏ và khó phân biệt hơn nhiều, nên nhóm em cần kiểm tra lại: từng kiểu, từng mức suy giảm ảnh hưởng đến từng lớp bệnh ra sao.',
             'Và hai hướng khắc phục, khi đặt trong cùng một giao thức, thì hướng nào thật sự tốt hơn.']], cls='mid'))

SLIDES.append(slide(0, 'Câu hỏi nghiên cứu', 'Câu hỏi nghiên cứu',
           '',
           '    <div class="rq4">' + ''.join(f'<div class="rqb"><b>{a}</b><span>{b}</span></div>' for a, b in qs) + '</div>', '',
           [['Từ khoảng trống đó, nhóm em đặt ra bốn câu hỏi nghiên cứu.'],
            ['Câu đầu tiên là bước đo: khi ảnh suy giảm, kết quả phân loại bị ảnh hưởng đến mức nào.',
             'Biết được mức ảnh hưởng rồi thì câu thứ hai là khắc phục: xử lý ảnh hay huấn luyện lại mô hình, cách nào hiệu quả hơn.'],
            ['Câu thứ ba đi sâu hơn vào hướng xử lý ảnh, tức là chọn kỹ thuật riêng cho từng ảnh thì có tốt hơn dùng chung một kỹ thuật cho mọi ảnh không.',
             'Và cuối cùng, câu thứ tư kiểm tra lại cả ba câu trên, xem các kết luận có còn đúng khi gặp kiểu suy giảm mới, hoặc ảnh đến từ một nguồn khác hay không.']]))

SLIDES.append(slide(1, 'Phương pháp thực hiện', 'Phương pháp thực hiện',
           '',
           quy_trinh(),
           '',
           [['Slide này là sơ đồ tổng quan quy trình của nhóm em, mình sẽ đi theo luồng từ trái sang phải.'],
            ['Đầu tiên, từ bộ dữ liệu DurianLDD gồm 4.437 ảnh thuộc 5 lớp bệnh, nhóm em tiền xử lý dữ liệu: gom các ảnh gần trùng lại rồi mới chia thành train, validation và test, để tránh rò rỉ dữ liệu.',
             'Tiếp theo, từ ảnh sạch, nhóm em tạo ảnh hỏng theo 14 kiểu suy giảm, mỗi kiểu 3 mức, tức là 42 điều kiện.',
             'Đưa các ảnh hỏng này vào mô hình, nhóm em đo được mô hình bị ảnh hưởng bao nhiêu, và đó là câu trả lời cho RQ1.'],
            ['Biết mô hình bị ảnh hưởng rồi, nhóm em thử hai hướng để khắc phục.',
             'Hướng thứ nhất là xử lý ảnh: ảnh hỏng đi qua bộ chọn để được sửa trước, rồi mới đưa vào mô hình, còn mô hình thì giữ nguyên.',
             'Hướng này trả lời RQ2 và RQ3.',
             'Hướng thứ hai là huấn luyện lại: ảnh huấn luyện được biến đổi để mô hình học lại, giúp mô hình quen với ảnh kém chất lượng.',
             'Hướng này cũng trả lời RQ2, khi đặt cạnh hướng thứ nhất.'],
            ['Sau đó, cả hai hướng cùng đi vào một bước đánh giá chung, đo macro F1 trên cùng 888 ảnh test, nên có thể so sánh trực tiếp với nhau.',
             'Cuối cùng, các kết quả được đưa qua bước kiểm chứng, với kiểu ảnh hỏng mới và ảnh từ một nguồn khác, để xem kết luận có còn đúng không, ứng với RQ4.'],
            ['Ở slide tiếp theo, em sẽ nói kỹ hơn về hai hướng khắc phục ở giữa sơ đồ.']]))

SLIDES.append(slide(1, 'Hai hướng tiếp cận', 'Hai hướng tiếp cận: xử lý ảnh và huấn luyện lại mô hình',
           '',
           hai_huong(),
           '',
           [['Bây giờ mình đi vào chi tiết hai hướng khắc phục.'],
            ['Ở hướng 1, xử lý ảnh, đầu vào là một ảnh hỏng.',
             'Ảnh này đi qua bộ chọn, bộ chọn đo mức nhiễu, độ sáng và độ mờ của ảnh để quyết định nên khử nhiễu, làm nét, hay để nguyên.',
             'Ảnh đã xử lý sau đó được đưa vào mô hình, và mô hình này giữ nguyên tham số như ban đầu, không huấn luyện thêm gì cả.',
             'Cuối cùng, mô hình trả ra tên bệnh.'],
            ['Hướng 2, huấn luyện lại, thì can thiệp ngay từ lúc huấn luyện.',
             'Ảnh để học được đưa qua bước data augmentation, tức là biến đổi ảnh trước khi cho mô hình học, theo một trong hai cách.',
             'Cách thứ nhất là TrivialAugment, mỗi ảnh được áp ngẫu nhiên một phép biến đổi tổng quát như xoay, đổi sáng hay đổi màu.',
             'Cách thứ hai là tăng cường suy giảm, tức làm hỏng ảnh theo đúng 14 kiểu suy giảm của nhóm em.',
             'Học trên những ảnh này, tham số của mô hình được huấn luyện lại.',
             'Đến lúc dự đoán, ảnh hỏng được đưa thẳng vào mô hình học lại mà không qua xử lý gì, và mô hình trả ra tên bệnh.'],
            ['Tóm lại, hướng 1 sửa ảnh và giữ nguyên mô hình, còn hướng 2 giữ nguyên ảnh và thay đổi mô hình.']]))

SLIDES.append(slide(2, 'Bộ dữ liệu', 'Bộ dữ liệu',
           '',
           f'''    <img class="fig" src="assets/img/nam_lop.jpg" style="width:1240px" alt="Ảnh mẫu của năm lớp trong DurianLDD">
    <div class="cap">Hình 0. Ảnh mẫu của năm lớp trong DurianLDD</div>
    <div class="two" style="align-items:stretch">
      <div class="box g"><h3>Bộ chính: {link("DurianLDD", DLDD)}</h3><ul><li>4.437 ảnh 224×224, 5 lớp</li><li>Train / val / test: 3.105 / 444 / 888</li><li>Ảnh gần trùng xếp chung một tập</li></ul></div>
      <div class="box"><h3>Bộ kiểm chứng: {link("Mendeley", MEND)}</h3><ul><li>2.474 ảnh, 6 lớp</li><li>Đã loại 121 ảnh gần trùng với bộ chính</li></ul></div>
    </div>''',
           '',
           [['Tiếp theo là hai bộ dữ liệu mà nhóm em sử dụng.'],
            ['Bộ chính là DurianLDD, gồm 4.437 ảnh lá sầu riêng kích thước 224×224, thuộc năm lớp như các ảnh phía trên: đốm tảo, rầy gây hại, lá khỏe, cháy lá và đốm Phomopsis.',
             'Bộ này được chia thành 3.105 ảnh train, 444 ảnh validation và 888 ảnh test, trong đó các ảnh gần trùng nhau được xếp chung vào một tập.'],
            ['Bộ thứ hai là Mendeley, dùng để kiểm chứng, gồm 2.474 ảnh thuộc 6 lớp, chụp ở Bình Phước và Tiền Giang.',
             'Nhóm em đã loại 121 ảnh gần trùng với bộ chính, để hai bộ thật sự tách biệt với nhau.']]))

fam = [('s_sach', '<b>Ảnh gốc</b>'), ('s_brightness_dark', 'Tối'), ('s_brightness_bright', 'Quá sáng'), ('s_lowlight', 'Thiếu sáng'), ('s_contrast_low', 'Tương phản thấp'),
       ('s_contrast_high', 'Tương phản cao'), ('s_blur', 'Mờ'), ('s_motion_blur', 'Mờ chuyển động'), ('s_lowres', 'Phân giải thấp'), ('s_noise', 'Nhiễu'),
       ('s_sensor_noise', 'Nhiễu cảm biến'), ('s_jpeg', 'Nén JPEG'), ('s_glare', 'Chói'), ('s_shadow', 'Bóng đổ'), ('s_color_cast', 'Lệch màu')]
SLIDES.append(slide(3, 'Benchmark 14 × 3', 'Benchmark: 14 kiểu suy giảm × 3 mức',
           'Ảnh sạch được biến đổi bằng phép mô phỏng có kiểm soát: <b>14 kiểu × 3 mức = 42 điều kiện</b>.',
           tiles(fam, 8, 'white-space:nowrap;gap:10px;width:100%'),
           f'Thêm <b>4 kiểu</b> từ {link("ImageNet-C", INC)}: độ sáng, nhiễu xung, mờ chuyển động và tuyết. Chỉ dùng để kiểm tra, <b>không dùng khi huấn luyện</b> (RQ4).',
           [['Có dữ liệu rồi, bước tiếp theo là tạo ảnh suy giảm.',
             'Nhóm em lấy chính ảnh sạch và biến đổi theo 14 kiểu như trên slide, từ tối, quá sáng, mờ, nhiễu cho đến nén JPEG hay lệch màu.',
             'Mỗi kiểu có ba mức nhẹ, vừa và nặng, nên tổng cộng là 42 điều kiện.'],
            ['Cái hay của cách làm này là lá và nhãn được giữ nguyên.',
             'Nên nếu macro F1 giảm, mình biết chắc phần giảm đó là do chính phép biến đổi gây ra.',
             'Các mức được chọn trên validation và cố định trước khi đánh giá trên test.'],
            ['Ngoài 14 kiểu này, nhóm em còn thêm 4 kiểu từ ImageNet-C là độ sáng, nhiễu xung, mờ chuyển động và tuyết.',
             'Bốn kiểu này không hề xuất hiện lúc huấn luyện, mà chỉ dùng để kiểm tra mô hình với kiểu chưa thấy, cho câu hỏi thứ tư.']]))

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
           [['Trước khi vào kết quả, em xin giới thiệu hai độ đo mà nhóm em sử dụng.'],
            ['Độ đo chính là macro F1, ở ô bên trái.',
             'F1 của một lớp kết hợp hai thứ: precision, tức trong những ảnh mô hình đoán là lớp đó thì bao nhiêu phần trăm đúng, và recall, tức trong những ảnh thật sự thuộc lớp đó thì mô hình nhận ra được bao nhiêu.',
             'Macro F1 lấy trung bình F1 của năm lớp với trọng số như nhau, nên lớp ít ảnh không bị lớp nhiều ảnh lấn át.'],
            ['Độ đo phụ là ECE, ở ô bên phải, dùng để xem độ tin cậy mà mô hình báo ra có khớp với thực tế hay không.',
             'Cách tính là chia ảnh thành 15 nhóm theo độ tin cậy, rồi xem trong mỗi nhóm, tỉ lệ đúng lệch bao nhiêu so với độ tin cậy.',
             'Ví dụ có 100 ảnh mô hình tin 90%, mà thực tế chỉ đúng 80 ảnh, thì nhóm đó lệch 0,10.'],
            ['Tóm lại, macro F1 càng gần 1 càng tốt, còn ECE càng gần 0 càng tốt.',
             'Còn khi so sánh hai phương pháp với nhau, nhóm em dùng thêm bootstrap 95% và kiểm định McNemar, em sẽ nói rõ ở slide sau.']]))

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
           [['Slide này gồm hai phần: bên trái là thiết lập huấn luyện, bên phải là cách nhóm em kết luận một phương pháp có thật sự tốt hơn hay không.'],
            ['Về thiết lập, các mô hình dùng hàm mất mát Cross-Entropy và bộ tối ưu AdamW, tốc độ học 2e-4 giảm dần theo lịch cosine.',
             'Batch size là 32, huấn luyện tối đa 30 epoch, và sẽ dừng sớm nếu 7 epoch liền không cải thiện.',
             'Cuối cùng, nhóm em giữ lại epoch có macro F1 trên validation cao nhất.'],
            ['Còn ở bên phải, lý do cần phần này là vì một chênh lệch nhỏ có thể chỉ do ngẫu nhiên.',
             'Cho nên mỗi mức tăng đều đi kèm khoảng tin cậy bootstrap 95%, và chỉ khi khoảng này không chứa 0 thì nhóm em mới coi là đủ căn cứ.',
             'Khi so trên cùng một mô hình, nhóm em dùng thêm kiểm định McNemar có hiệu chỉnh Holm.',
             'Riêng với huấn luyện lại, mỗi cách chạy 3 seed, và chênh lệch phải lớn hơn 2,5 lần độ lệch chuẩn giữa các seed.'],
            ['Và một điểm quan trọng: mức ảnh suy giảm và ngưỡng của bộ chọn đều được chốt trước khi mở tập test.']]))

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
           [['Bây giờ mình đi vào các thực nghiệm.',
             'Việc đầu tiên là chọn mô hình tham chiếu, vì mọi so sánh phía sau đều dựa trên mô hình này.',
             'Nhóm em thử năm mô hình đại diện cho năm nhóm kiến trúc, từ phương pháp truyền thống HOG kết hợp SVM cho đến Transformer là Swin-Tiny.'],
            ['Nhìn vào bảng bên trái, HOG kết hợp SVM và MobileNetV3 thấp hơn hẳn nên nhóm em không xét tiếp.',
             'Ba mạng sâu còn lại thì chênh nhau không quá 0,01 trên ảnh sạch, tức là gần như ngang nhau.',
             'Vậy làm sao chọn? Nhóm em xét thêm xem mô hình nào giảm ít nhất khi ảnh suy giảm.'],
            ['Đó là hình bên phải.',
             'Swin-Tiny chỉ giảm 0,136, trong khi ConvNeXt-Tiny giảm 0,219 và ResNet-50 giảm tới 0,260.',
             'Vì vậy nhóm em chọn Swin-Tiny làm mô hình tham chiếu cho các thực nghiệm tiếp theo.']]))

SLIDES.append(slide(3, 'TN2 Độ nhạy', 'Thực nghiệm 2. Độ nhạy với ảnh suy giảm',
           '',
           '''    <div class="two" style="grid-template-columns:960px 1fr;gap:50px;align-items:center">
      <div><img class="fig" src="assets/hinh/do_nhay.png" style="width:1011px;max-width:100%;padding:8px" alt="Bản đồ nhiệt mức giảm macro F1 theo kiểu và mức ảnh suy giảm"><div class="cap">Hình 2. Mức giảm macro F1 so với ảnh sạch theo kiểu và mức ảnh suy giảm (test)</div></div>
      <div class="col"><ul><li>Macro F1: ảnh sạch <b>0,962</b> → trung bình 42 điều kiện <b class="r">0,869</b></li><li><b>34/42</b> điều kiện giảm có ý nghĩa thống kê</li><li>Nặng nhất ở mức 3: <b class="r">nén JPEG</b> (0,375), <b class="r">mờ</b> (0,304)</li><li>Lá bị rầy chịu ảnh hưởng lớn nhất: recall còn <b class="r">9%</b> khi ảnh mờ nặng</li></ul></div>
    </div>''',
           '',
           [['Có mô hình rồi, thực nghiệm 2 sẽ trả lời câu hỏi đầu tiên: ảnh suy giảm làm mô hình giảm bao nhiêu.',
             'Mỗi ô trên bản đồ nhiệt này là mức giảm macro F1 so với ảnh sạch, theo từng kiểu và từng mức.'],
            ['Nhìn tổng thể, macro F1 giảm từ 0,962 trên ảnh sạch xuống trung bình 0,869.',
             'Và 34 trên 42 điều kiện giảm có ý nghĩa thống kê, tức là đây không phải chuyện ngẫu nhiên.'],
            ['Các bạn có thể thấy màu đậm dần từ trái sang phải, nghĩa là ảnh càng hỏng thì mô hình càng giảm.',
             'Ở mức 3, nặng nhất là nén JPEG giảm 0,375 và mờ giảm 0,304, trong khi tương phản thấp gần như không ảnh hưởng gì.'],
            ['Còn nếu xét theo lớp, lá bị rầy là lớp chịu thiệt nặng nhất.',
             'Khi ảnh mờ nặng, mô hình chỉ nhận đúng 9% ảnh lớp này, phần lớn bị đoán nhầm thành đốm Phomopsis.',
             'Nhóm em cho rằng vì vết rầy chích rất nhỏ, nên khi ảnh mờ là chi tiết đó mất đi.']]))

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
           [['Đã thấy mô hình bị giảm, câu hỏi tự nhiên tiếp theo là làm sao bù lại.',
             'Cách đơn giản nhất mà ai cũng nghĩ tới là áp cùng một kỹ thuật xử lý cho mọi ảnh.',
             'Nhưng kết quả thì không như mong đợi: tốt nhất là chỉnh gamma cũng chỉ tăng 0,001, còn unsharp mask mạnh thậm chí làm macro F1 giảm tới 0,120.'],
            ['Em giải thích nhanh hai kỹ thuật trong bảng.',
             'Unsharp mask là phép làm nét: mình lấy phần chênh lệch giữa ảnh gốc và bản làm mờ của nó, rồi cộng thêm vào ảnh để cạnh rõ hơn.',
             'Còn lọc song phương thì làm mịn ảnh nhưng vẫn giữ được các đường cạnh.'],
            ['Nếu chỉ xét những cặp kỹ thuật với kiểu suy giảm hợp nhau về nguyên lý, thì có 5 cặp thật sự có lợi như trong bảng.',
             'Lớn nhất là unsharp mask cho ảnh độ phân giải thấp, tăng 0,089.'],
            ['Nhưng vấn đề nằm ở chỗ, kỹ thuật giúp được kiểu này lại hại kiểu khác.',
             'Ví dụ unsharp mask mạnh giúp ảnh mờ, nhưng với ảnh nhiễu thì nó khuếch đại luôn cả nhiễu, làm macro F1 giảm 0,38.',
             'Từ đây nhóm em thấy cần một cách chọn kỹ thuật riêng cho từng ảnh, và đó chính là bộ chọn ở thực nghiệm 5.']]))

SLIDES.append(slide(3, 'TN4 Huấn luyện lại', 'Thực nghiệm 4. Huấn luyện lại với augmentation suy giảm',
           '',
           '''    <div class="two" style="grid-template-columns:1200px 1fr;gap:40px;align-items:center">
      <div><img class="fig" src="assets/hinh/theo_muc.png" style="width:1260px;max-width:100%;padding:8px" alt="Macro F1 theo mức ảnh suy giảm của bốn phương pháp thống"><div class="cap">Hình 5. Macro F1 theo mức ảnh suy giảm, trung bình 14 kiểu (test)</div></div>
      <div class="col"><div class="sub">Cách làm</div><ul><li>50% ảnh train bị làm suy giảm theo 14 kiểu</li><li>3 seed</li></ul><div class="sub">Kết quả</div><ul><li>Trung bình 42 điều kiện: <b class="r">+0,070</b></li><li>Mức 3: <b>0,950</b> so với 0,782 khi không xử lý</li></ul></div>
    </div>''',
           '',
           [['Nhưng trước khi đến bộ chọn, mình xem hướng thứ hai: huấn luyện lại.',
             'Ở thực nghiệm 4, nhóm em huấn luyện lại Swin-Tiny, trong đó mỗi ảnh train có 50% khả năng bị làm suy giảm theo một trong 14 kiểu.',
             'Mọi cấu hình khác giữ nguyên như baseline, và nhóm em chạy 3 seed.'],
            ['Hình bên trái cho thấy macro F1 khi ảnh hỏng dần, từ ảnh sạch đến mức 3.',
             'Lúc ảnh còn sạch, các phương pháp gần như bằng nhau.',
             'Nhưng càng sang phải thì khoảng cách càng rõ: ở mức 3, không xử lý chỉ còn 0,782, bộ chọn 0,805, TrivialAugment 0,896, còn augmentation suy giảm vẫn giữ được 0,950.'],
            ['Tính trung bình trên cả 42 điều kiện, huấn luyện lại với ảnh suy giảm tăng macro F1 thêm 0,070.',
             'Đây là mức tăng lớn nhất trong tất cả các phương pháp nhóm em thử.']]))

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
           [['Giờ mình quay lại hướng xử lý ảnh với thực nghiệm 5, là bộ chọn.',
             'Như đã thấy ở thực nghiệm 3, mỗi ảnh cần một cách xử lý riêng, nên bộ chọn sẽ nhìn vào từng ảnh rồi quyết định.',
             'Bộ chọn chỉ là một tập luật ngưỡng, không phải mô hình học sâu, nên không cần huấn luyện lại Swin-Tiny.'],
            ['Hình bên trái mô tả hai luật.',
             'Luật thứ nhất: nếu ảnh nhiễu nhiều thì lọc song phương, trừ khi ảnh quá tối, vì vùng tối rất dễ bị nhầm là nhiễu.',
             'Luật thứ hai: nếu ảnh bị đo là mờ thì làm nét bằng unsharp mask, trừ khi ảnh còn nhiễu.',
             'Luật nhiễu được xét trước, vì như mình đã thấy, làm nét một ảnh nhiễu là khuếch đại luôn cái nhiễu.',
             'Các ngưỡng được chọn trên validation, rồi khóa lại trước khi mở test.'],
            ['Để biết thành phần nào quan trọng, nhóm em làm ablation ở bảng bên phải, tức là bỏ lần lượt từng phần rồi đo lại.',
             'Bỏ luật mờ là giảm nhiều nhất, 0,014, nên đây là phần quan trọng nhất.',
             'Còn nếu cứ làm nét mạnh cho mọi ảnh thì giảm tới 0,133, cho thấy chọn theo từng ảnh là cần thiết.',
             'Thú vị là ngay cả oracle, tức biết trước ảnh bị kiểu gì, cũng chỉ hơn bộ chọn có 0,006.'],
            ['Trên tập test, bộ chọn tăng macro F1 thêm 0,017, với khoảng tin cậy từ 0,014 đến 0,020, và chỉ mất tối đa 7 mili giây cho mỗi ảnh.',
             'Mức tăng này có ý nghĩa thống kê, nhưng phải thừa nhận là vẫn còn nhỏ.']]))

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
           [['Thực nghiệm 6 trả lời vế đầu của RQ4: các phương pháp có còn hiệu quả với kiểu suy giảm mà mô hình chưa gặp khi huấn luyện hay không.',
             'Các thực nghiệm trước đều đo trên 14 kiểu đã dùng khi huấn luyện và khi chọn ngưỡng cho bộ chọn.'],
            ['Để có kiểu chưa thấy, nhóm em lấy 29 kiểu ứng viên từ ImageNet-C và ImageNet-C-bar.',
             'Với mỗi kiểu, nhóm em chọn 3 mức sao cho mức giảm macro F1 tương đương ba mức của 14 kiểu đã thấy, và sau bước khớp độ khó này còn lại 9 kiểu.',
             'Nhóm em dùng khoảng cách MSD, tức Minimal Sample Distance, để đo mỗi kiểu cách dữ liệu huấn luyện bao xa; MSD càng nhỏ thì kiểu đó càng giống ảnh mô hình đã học.',
             'Ngưỡng phân biệt kiểu gần và kiểu xa là 3,14.',
             'Cuối cùng, 4 kiểu được dành riêng cho tập test là độ sáng, nhiễu xung, mờ chuyển động và tuyết, như các ảnh bên dưới.'],
            ['Bảng bên phải là macro F1 trên test của từng kiểu, lấy trung bình ba mức, và dòng đầu là MSD của mỗi kiểu.',
             'Mờ chuyển động với MSD 1,29 và nhiễu xung với 1,40 là hai kiểu gần dữ liệu huấn luyện, còn tuyết với 3,77 là kiểu xa nhất.',
             'Khi không xử lý, macro F1 trung bình trên 4 kiểu là 0,850.'],
            ['Từ bảng, nhóm em rút ra ba kết quả.',
             'Thứ nhất, bộ chọn chỉ có lợi rõ ở mờ chuyển động, tăng 0,046 từ 0,866 lên 0,912, nhưng giảm 0,010 ở nhiễu xung.',
             'Thứ hai, so với baseline huấn luyện lại đạt 0,897, TrivialAugment tăng 0,030 lên 0,927 và đủ căn cứ, còn augmentation suy giảm tăng 0,024 lên 0,921 nhưng chưa đủ căn cứ.',
             'Thứ ba, tuyết là kiểu khó nhất vì khác xa dữ liệu huấn luyện; ở kiểu này augmentation suy giảm chỉ đạt 0,783, thấp hơn baseline với 0,822.']]))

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
           [['Ở thực nghiệm 6, TrivialAugment là augmentation tổng quát nhưng đạt kết quả ngang augmentation suy giảm trên kiểu chưa thấy.',
             'Vì vậy thực nghiệm 7 tách nguồn gốc của mức tăng khi huấn luyện lại: mức tăng đến từ việc mô hình thấy nhiều phép biến đổi nói chung, hay từ việc học đúng 14 kiểu suy giảm của benchmark.'],
            ['Nhóm em huấn luyện bốn cách trên cùng Swin-Tiny, cùng 30 epoch, và đo trên tập test.',
             'Baseline chỉ dùng lật và xoay thông thường.',
             'TrivialAugment chọn ngẫu nhiên một phép biến đổi cho mỗi ảnh, gồm cả phép đổi sáng, đổi màu và đổi tương phản.',
             'Augmentation suy giảm mô phỏng đúng 14 kiểu của benchmark.',
             'Ba cách này đều chạy 3 seed.',
             'Cách thứ tư là TrivialAugment hình học, chỉ giữ các phép xoay, cắt xiên và dịch ảnh, bỏ các phép đổi sáng và đổi màu; cách này mới chạy 1 seed.'],
            ['Kết quả trong bảng cho ba phát hiện.',
             'Thứ nhất, trên 14 kiểu đã thấy, baseline đạt 0,898, TrivialAugment đạt 0,943 và augmentation suy giảm đạt 0,968, nên TrivialAugment đã tăng 0,045 trên tổng mức tăng 0,070, tức đóng góp 64%.',
             'Thứ hai, phần 0,025 còn lại nhờ học đúng kiểu suy giảm chỉ có trên kiểu đã thấy; trên 4 kiểu chưa thấy, TrivialAugment đạt 0,927 và augmentation suy giảm đạt 0,921, chưa phân biệt được.',
             'Thứ ba, TrivialAugment hình học đạt 0,884 trên kiểu đã thấy, thấp hơn baseline 0,014, dù kết quả này mới có 1 seed.'],
            ['Từ đó nhóm em rút ra hai kết luận ở khung dưới.',
             'Lợi ích của TrivialAugment không đến từ augmentation nói chung, vì khi bỏ các phép đổi sáng và đổi màu thì lợi ích mất đi; đây là các phép gần với các kiểu suy giảm của benchmark.',
             'Và học đúng kiểu suy giảm chỉ thêm lợi thế trên những kiểu mô hình đã gặp khi huấn luyện.']]))

SLIDES.append(slide(3, 'Đánh giá cuối', 'Đánh giá cuối trên tập test',
           '',
           '''    <img class="fig" src="assets/hinh/sau_he.png" style="width:989px;max-width:100%;padding:8px" alt="Macro F1 của sáu phương pháp trên kiểu đã thấy và chưa thấy">
    <div class="cap">Hình 6. Macro F1 của sáu phương pháp trên tập test (vạch lỗi: độ lệch chuẩn 3 seed)</div>''',
           ['<b>Huấn luyện lại &gt; bộ chọn &gt; không xử lý</b> ở cả kiểu đã thấy và chưa thấy',
            'Huấn luyện lại với augmentation suy giảm còn giảm ECE: <b>0,069 → 0,014</b>'],
           [['Slide này tổng hợp macro F1 của sáu phương pháp trên tập test.',
             'Cột xanh là 14 kiểu đã thấy, cột cam là 4 kiểu chưa thấy.',
             'Ba nhóm cột bên trái giữ nguyên mô hình, gồm không xử lý, bộ chọn và oracle theo kiểu; ba nhóm bên phải là huấn luyện lại, chạy 3 seed.'],
            ['Ở hướng giữ nguyên mô hình, trên kiểu đã thấy, không xử lý đạt 0,869, bộ chọn đạt 0,886 và oracle đạt 0,889.',
             'Oracle biết trước kiểu suy giảm nhưng chỉ hơn bộ chọn 0,003, nên dư địa cải thiện bộ chọn bằng cách chọn kỹ thuật chính xác hơn là rất nhỏ.'],
            ['Ở hướng huấn luyện lại, baseline đạt 0,898, TrivialAugment đạt 0,943 và augmentation suy giảm đạt 0,968.',
             'Trên kiểu chưa thấy, thứ tự giữa hai hướng vẫn giữ nguyên, nhưng TrivialAugment với 0,927 và augmentation suy giảm với 0,921 không còn phân biệt được.',
             'Mỗi hướng chỉ được so với mốc của chính nó, vì 0,869 và 0,898 thuộc hai mô hình có cấu hình huấn luyện khác nhau.'],
            ['Tóm lại, ở cả kiểu đã thấy và chưa thấy, huấn luyện lại cho kết quả cao nhất, sau đó đến bộ chọn, và thấp nhất là không xử lý.',
             'Ngoài ra, huấn luyện lại với augmentation suy giảm còn giảm ECE từ 0,069 xuống 0,014, tức độ tin cậy mô hình báo ra sát với tỉ lệ đúng thực tế hơn.']]))

SLIDES.append(slide(3, 'Kiểm chứng 1', 'Kiểm chứng 1. Đổi nguồn ảnh',
           '',
           '''    <div class="two" style="grid-template-columns:1100px 1fr;gap:26px;align-items:center">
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
           [['Các thực nghiệm từ 1 đến 7 chỉ làm suy giảm ảnh nhân tạo trên DurianLDD, nên vườn, thiết bị và cách chụp không thay đổi.',
             'Trong thực tế, ảnh còn khác nhau ở cả ba yếu tố này.',
             'Vì vậy phép kiểm chứng thứ nhất trả lời vế sau của RQ4: mô hình và các phương pháp có còn hiệu quả với ảnh từ nguồn khác hay không.'],
            ['Trước khi chạy, nhóm em ghi sẵn ba giả thiết.',
             'G1: đổi nguồn ảnh làm macro F1 của mô hình giảm ít nhất 0,10.',
             'G2: xử lý ảnh, gồm kỹ thuật cố định và bộ chọn, không giúp được, vì ảnh Mendeley không bị mờ hay nhiễu theo kiểu của benchmark.',
             'G3: TrivialAugment hơn baseline rõ rệt, vì các phép đổi màu, tương phản và hình học gần với khác biệt giữa hai nguồn ảnh.'],
            ['Đầu vào là các phương pháp đã khóa trên DurianLDD, không huấn luyện lại, cùng 1.676 ảnh sạch của Mendeley thuộc 4 lớp chung.',
             'Đầu ra là macro F1 trên Mendeley, so với macro F1 trên ảnh sạch DurianLDD cùng 4 lớp.',
             'Ở Hình 7 bên phải, cột xám là DurianLDD và cột xanh là Mendeley: mọi phương pháp đều giảm từ khoảng 0,97 xuống còn 0,75 đến 0,77.'],
            ['Đối chiếu kết quả với giả thiết ở khung dưới.',
             'G1 đúng: macro F1 giảm 0,21, từ 0,969 xuống 0,756, và không phải do lỗi dữ liệu, vì mô hình huấn luyện ngay trên Mendeley đạt 0,951.',
             'G2 đúng: bộ chọn còn làm giảm thêm 0,007.',
             'G3 sai: TrivialAugment chỉ hơn baseline 0,021, chưa đủ căn cứ.',
             'Do đó, chưa phương pháp nào trong đồ án khắc phục được việc đổi nguồn ảnh.']], cls='tight'))

SLIDES.append(slide(3, 'Vì sao đổi nguồn ảnh', 'Vì sao đổi nguồn ảnh làm macro F1 giảm 0,21?',
           '',
           '''    <div class="two" style="grid-template-columns:1fr 740px;gap:26px;align-items:center">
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
           [['Mức giảm 0,21 khi đổi nguồn lớn hơn nhiều so với mức giảm 0,093 do ảnh suy giảm, nên nhóm em kiểm tra lần lượt từng nguyên nhân có thể.'],
            ['Nguyên nhân thứ nhất là lỗi dữ liệu.',
             'Khả năng này bị loại, vì mô hình huấn luyện ngay trên Mendeley đạt 0,951.'],
            ['Nguyên nhân thứ hai là cách nén ảnh: DurianLDD lưu ở 224×224 với JPEG chất lượng 75, còn Mendeley lưu ở 400×400 với chất lượng 95.',
             'Nhóm em nén Mendeley về đúng 224 và JPEG 75 rồi đo lại.',
             'Mô hình tham chiếu chỉ tăng từ 0,756 lên 0,770, tức 0,014, chưa phân biệt được, còn các mô hình huấn luyện lại còn giảm thêm 0,02 đến 0,03.',
             'Vì vậy cách nén không giải thích được mức giảm.'],
            ['Thứ ba, nhóm em kiểm tra theo chiều ngược lại: huấn luyện trên Mendeley rồi thử trên DurianLDD.',
             'Mô hình đạt 0,989 trên Mendeley nhưng chỉ còn 0,555 trên DurianLDD, tức giảm 0,43, lớn hơn mức giảm 0,22 của chiều xuôi.',
             'Lớp cháy lá chỉ được nhận đúng từ 17 đến 59%.',
             'Như vậy độ lệch xảy ra theo cả hai chiều, không phải do một bộ dữ liệu kém hơn bộ kia.'],
            ['Thứ tư là khả năng hai bộ gán nhãn mâu thuẫn, nhất là ở cặp Phomopsis và cháy lá.',
             'Nhóm em huấn luyện một mô hình trên cả hai bộ: mô hình đạt 0,976 trên DurianLDD và 0,985 trên Mendeley, và tỉ lệ Phomopsis bị đoán thành cháy lá giảm từ 27% xuống 0%.',
             'Nếu nhãn mâu thuẫn thì một mô hình không thể đạt kết quả cao trên cả hai bộ cùng lúc, nên khả năng này cũng bị loại.'],
            ['Khác biệt còn lại là cách chụp: như Hình 8, Mendeley chụp cận một lá, còn DurianLDD chụp cả cành trên nền vườn.',
             'Kết luận ở khung dưới là macro F1 giảm vì mô hình chưa thấy nguồn ảnh mới, không phải do dữ liệu, cách nén hay nhãn.']]))

SLIDES.append(slide(3, 'Kiểm chứng 2', 'Kiểm chứng 2. Lặp lại toàn bộ quy trình trên Mendeley',
           '',
           '''    <div class="two" style="grid-template-columns:720px 1fr;gap:30px;align-items:center">
      <div class="col"><ul>
        <li><b>Mục tiêu</b>: kết luận RQ1–RQ3 có chỉ đúng riêng trên DurianLDD?</li>
        <li><b>Đầu vào</b>: Mendeley 6 lớp, 2.474 ảnh<ul><li>Train / val / test: 1.733 / 249 / 492</li></ul></li>
        <li><b>Làm lại từ đầu</b>, giữ nguyên cấu hình<ul><li>Swin-Tiny mới, 42 điều kiện</li><li>Kỹ thuật cố định, bộ chọn (giữ ngưỡng)</li><li>Huấn luyện lại, 1 seed</li></ul></li>
        <li><b>Đầu ra</b>: đối chiếu <b>5 kỳ vọng</b> ghi trước (<b>4/5</b> lặp lại)</li></ul></div>
      <div><img class="fig" src="assets/hinh/lap_lai.png" style="width:880px;max-width:100%;padding:6px" alt="Macro F1 của sáu phương pháp trên DurianLDD và Mendeley">
      <div class="cap">Hình 0. Macro F1 trung bình 42 điều kiện ảnh suy giảm (test)</div></div>
    </div>''',
           ['<b>K1</b> Thứ tự độ nhạy theo họ ảnh suy giảm giống DurianLDD: <b>lặp lại</b> ✓',
            '<b>K2</b> Không kỹ thuật cố định nào hơn trung bình (đúng), nhưng có <b>6 cặp có lợi mới</b>: làm nét cho ảnh mờ, lọc cho ảnh nhiễu ở <b>mức mạnh/nhẹ ngược với DurianLDD</b>, thêm lọc song phương cho <b>ảnh thiếu sáng</b>: <b>một phần</b>',
            '<b>K3</b> Bộ chọn tăng F1: <b>lặp lại</b> ✓',
            '<b>K4</b> Thứ tự huấn luyện lại: <b>lặp lại</b> ✓',
            '<b>K5</b> TrivialAugment hình học không có lợi: <b>lặp lại</b> ✓'],
           [['Phép kiểm chứng thứ hai kiểm tra xem các kết luận của RQ1 đến RQ3 có chỉ đúng riêng trên DurianLDD hay không.'],
            ['Đầu vào là bộ Mendeley với đủ 6 lớp, gồm 2.474 ảnh, chia thành 1.733 ảnh train, 249 ảnh validation và 492 ảnh test.',
             'Nhóm em làm lại toàn bộ quy trình từ đầu và giữ nguyên cấu hình đã khóa trên DurianLDD.',
             'Cụ thể, nhóm em huấn luyện một Swin-Tiny mới, tạo lại 42 điều kiện ảnh suy giảm, áp dụng các kỹ thuật cố định và bộ chọn với nguyên ngưỡng cũ, và huấn luyện lại với 1 seed.',
             'Đầu ra là đối chiếu với 5 kỳ vọng đã ghi trước khi chạy.'],
            ['Hình 9 đặt hai bộ cạnh nhau, giá trị là macro F1 trung bình 42 điều kiện trên test.',
             'Thứ tự các phương pháp gần như giống nhau ở hai bộ: trên Mendeley, bộ chọn đạt 0,882 so với 0,863 khi không xử lý, và augmentation suy giảm cao nhất với 0,947.'],
            ['Kết quả đối chiếu 5 kỳ vọng nằm ở khung dưới.',
             'K1: thứ tự độ nhạy theo họ ảnh suy giảm giống DurianLDD, được lặp lại.',
             'K2 chỉ đúng một phần: vẫn không có kỹ thuật cố định nào hơn trung bình, nhưng xuất hiện 6 cặp có lợi mới.',
             'Làm nét vẫn có lợi cho ảnh mờ và lọc vẫn có lợi cho ảnh nhiễu, nhưng mức mạnh nhẹ phù hợp lại ngược với DurianLDD, và lọc song phương có thêm lợi ích với ảnh thiếu sáng.',
             'K3: bộ chọn tăng macro F1, được lặp lại.',
             'K4: thứ tự huấn luyện lại là augmentation suy giảm, rồi TrivialAugment, rồi baseline, được lặp lại.',
             'K5: TrivialAugment hình học không có lợi, cũng được lặp lại.'],
            ['Như vậy 4 trên 5 kết luận được lặp lại trên bộ dữ liệu thứ hai.',
             'Do phép kiểm tra này mới chạy 1 seed, mức bằng chứng yếu hơn kết quả trên DurianLDD.']], cls='tight'))

SLIDES.append(slide(3, 'Phân tích lỗi', 'Phân tích lỗi bằng Grad-CAM',
           '',
           '''    <div class="two" style="grid-template-columns:660px 1fr;gap:50px;align-items:center">
      <img class="fig" src="assets/img/gradcam.jpg" style="width:660px;margin:0;padding:6px" alt="Grad-CAM trên ba ảnh lá bị rầy">
      <div class="gc" style="height:600px"><div><b style="color:#1f6b2c">Xử lý có ích</b><br>Ảnh phân giải thấp được làm nét, nên mô hình dự đoán đúng trở lại.</div><div><b class="r">Xử lý gây hại</b><br>Ảnh tương phản thấp bị bộ chọn nhận nhầm là ảnh mờ. Sau khi làm nét, vùng chú ý chuyển sang cành cây và dự đoán sai.</div><div><b>Không phục hồi được</b><br>Tương phản quá cao đã xóa mất chi tiết, nên cả hai phương pháp đều dự đoán sai.</div></div>
    </div>''',
           ['48 ca, 4 loại: bộ chọn sửa đúng thì chú ý quay về vùng ảnh sạch (IoU <b>0,44 → 0,61</b>)',
            'Huấn luyện lại giữ chú ý gần ảnh sạch hơn ở <b>7/8</b> nhóm ca'],
           [['Để hiểu vì sao các phương pháp sửa được hoặc làm sai, nhóm em phân tích lỗi bằng Grad-CAM, trong đó vùng màu đỏ là vùng ảnh ảnh hưởng nhiều nhất đến dự đoán.',
             'Nhóm em chọn 48 ca ở mức 3 trên tập test, chia thành 4 loại: bộ chọn sửa đúng, bộ chọn làm sai, lớp rầy bị đoán nhầm, và huấn luyện lại sửa được.',
             'Mỗi loại gồm ca ở kiểu đã thấy và ca ở kiểu chưa thấy, tức 8 nhóm ca.'],
            ['Hình bên trái là ba ví dụ, tương ứng với ba ô bên phải.',
             'Hàng đầu là trường hợp xử lý có ích: ảnh phân giải thấp được làm nét, và mô hình dự đoán đúng trở lại.',
             'Hàng thứ hai là trường hợp xử lý gây hại: ảnh tương phản thấp bị bộ chọn nhận nhầm là ảnh mờ, sau khi làm nét thì vùng chú ý chuyển sang cành cây và dự đoán sai.',
             'Hàng thứ ba là trường hợp không phục hồi được: tương phản quá cao đã xóa mất chi tiết của lá, nên cả bộ chọn và mô hình huấn luyện lại đều dự đoán sai.'],
            ['Để định lượng, nhóm em đo IoU giữa vùng chú ý trên ảnh suy giảm và trên ảnh sạch.',
             'Khi bộ chọn sửa đúng, IoU tăng từ 0,44 lên 0,61, tức vùng chú ý quay về gần với ảnh sạch.',
             'Mô hình huấn luyện lại giữ vùng chú ý gần ảnh sạch hơn mô hình gốc ở 7 trên 8 nhóm ca.',
             'Vì các ca được chọn theo kết quả đúng sai, nhóm em chỉ xem đây là xu hướng, không dùng để kết luận nguyên nhân.']]))

SLIDES.append(slide(4, 'Kết luận', 'Kết luận: trả lời bốn câu hỏi nghiên cứu',
           '',
           '''    <div class="rqgrid"><div class="rqc"><div class="rqq"><b>RQ1</b> Khi chất lượng ảnh suy giảm, kết quả phân loại bị ảnh hưởng ở mức độ nào?</div><div class="rqa"><ul><li>Macro F1 giảm từ 0,962 xuống 0,869 (<b>−0,093</b>)</li><li>Nặng nhất ở mức 3: <b>JPEG</b> −0,375 và <b>mờ</b> −0,304</li><li>Lớp <b>rầy</b> chịu ảnh hưởng lớn nhất: recall còn <b>9%</b> khi mờ nặng</li></ul></div></div><div class="rqc"><div class="rqq"><b>RQ2</b> Để khắc phục, xử lý ảnh hay huấn luyện lại mô hình hiệu quả hơn?</div><div class="rqa"><ul><li><b>Huấn luyện lại</b> tăng <b>+0,070</b>, hiệu quả hơn khoảng <b>4 lần</b></li><li>Xử lý ảnh chỉ tăng <b>+0,017</b> (biết trước kiểu suy giảm: +0,020)</li></ul></div></div><div class="rqc"><div class="rqq"><b>RQ3</b> Chọn kỹ thuật theo từng ảnh có hơn dùng một kỹ thuật cho mọi ảnh không?</div><div class="rqa"><ul><li><b>Có</b>: bộ chọn tăng <b>+0,017</b> (KTC 0,014–0,020)</li><li>Kỹ thuật cố định tốt nhất chỉ tăng <b>+0,001</b></li><li>Chỉ <b>5/33</b> cặp (kỹ thuật × kiểu suy giảm) có lợi</li><li>Mức tăng nhỏ: <b>1,7</b> điểm phần trăm</li></ul></div></div><div class="rqc"><div class="rqq"><b>RQ4</b> Kết quả có còn đúng với kiểu suy giảm mới hoặc ảnh từ nguồn khác không?</div><div class="rqa"><ul><li><b>Kiểu mới: còn đúng</b> (0,921–0,927 so với 0,897)</li><li><b>Bộ thứ hai: 4/5 kết luận lặp lại</b> (độ nhạy, bộ chọn, huấn luyện lại, TrivialAugment hình học); khác ở cặp kỹ thuật có lợi</li><li><b>Nguồn ảnh khác: không</b> (giảm 0,21); cần thêm ảnh có nhãn của nguồn mới</li></ul></div></div></div>''',
           ['Ảnh suy giảm làm giảm macro F1, <b>huấn luyện lại</b> khắc phục tốt nhất; <b>đổi nguồn ảnh</b> cần thêm ảnh có nhãn từ nguồn mới'],
           [['Phần kết luận trả lời lần lượt bốn câu hỏi nghiên cứu.'],
            ['Với RQ1, khi chất lượng ảnh suy giảm, macro F1 giảm từ 0,962 xuống 0,869, tức giảm 0,093.',
             'Nặng nhất là ở mức 3, với nén JPEG giảm 0,375 và mờ giảm 0,304.',
             'Lớp rầy chịu ảnh hưởng lớn nhất: khi ảnh mờ nặng, recall của lớp này chỉ còn 9%.'],
            ['Với RQ2, huấn luyện lại tăng macro F1 thêm 0,070, hiệu quả hơn xử lý ảnh khoảng 4 lần.',
             'Xử lý ảnh chỉ tăng 0,017, và ngay cả khi biết trước kiểu suy giảm cũng chỉ tăng 0,020.'],
            ['Với RQ3, câu trả lời là có: bộ chọn tăng 0,017, khoảng tin cậy từ 0,014 đến 0,020, trong khi kỹ thuật cố định tốt nhất chỉ tăng 0,001.',
             'Lý do là chỉ 5 trên 33 cặp kỹ thuật và kiểu suy giảm có lợi, nên cần chọn đúng kỹ thuật cho từng ảnh.',
             'Tuy vậy, mức tăng này còn nhỏ, chỉ 1,7 điểm phần trăm.'],
            ['Với RQ4, câu trả lời phụ thuộc vào loại thay đổi.',
             'Với kiểu suy giảm mới, kết luận vẫn đúng: huấn luyện lại đạt 0,921 đến 0,927, so với 0,897 của baseline.',
             'Trên bộ dữ liệu thứ hai, 4 trên 5 kết luận được lặp lại, gồm độ nhạy, bộ chọn, huấn luyện lại và TrivialAugment hình học; điểm khác là các cặp kỹ thuật có lợi.',
             'Với nguồn ảnh khác thì không: macro F1 giảm 0,21, và cần thêm ảnh có nhãn của nguồn mới để khắc phục.']]))

SLIDES.append(slide(4, 'Giá trị và hạn chế', 'Đóng góp, hạn chế và hướng phát triển',
           '',
           '''    <div class="box g" style="margin-bottom:16px;display:flex;gap:28px;align-items:center"><div style="flex:1"><h3 style="font-size:42px">Kết quả cho thấy</h3><ul>
      <li><b>Xử lý ảnh</b> chỉ tăng <b class="r">+0,017</b>, lợi ích chủ yếu từ <b>làm nét ảnh mờ</b></li>
      <li><b>Huấn luyện lại</b> tăng <b class="r">+0,070</b>, kiểu chưa thấy vẫn +0,024–0,030</li>
      <li><b>Đổi nguồn ảnh</b> giảm <b class="r">0,21</b>, nặng hơn ảnh suy giảm (0,093)</li>
      <li><b>Bộ dữ liệu thứ hai</b>: <b class="r">4/5</b> kết luận lặp lại</li></ul></div>
      <svg class="mini" viewBox="0 0 700 290" width="640" height="265" role="img" aria-label="Thay đổi macro F1"><text x="350" y="26" text-anchor="middle" font-size="24" font-weight="700" fill="#1f3a30">Thay đổi macro F1</text><line x1="500" y1="44" x2="500" y2="284" stroke="#33584c" stroke-width="2"/><g font-size="23" fill="#1f3a30"><text x="190" y="86" text-anchor="end">Ảnh suy giảm</text><rect x="422" y="62" width="78" height="38" rx="3" fill="#e45756"/><text x="414" y="90" text-anchor="end" font-weight="700">−0,093</text><text x="190" y="146" text-anchor="end">Đổi nguồn ảnh</text><rect x="290" y="122" width="210" height="38" rx="3" fill="#b83a3a"/><text x="282" y="150" text-anchor="end" font-weight="700">−0,210</text><text x="190" y="206" text-anchor="end">Xử lý ảnh</text><rect x="500" y="182" width="17" height="38" rx="3" fill="#8aa0b8"/><text x="528" y="210" font-weight="700">+0,017</text><text x="190" y="266" text-anchor="end">Huấn luyện lại</text><rect x="500" y="242" width="70" height="38" rx="3" fill="#4a9a6b"/><text x="582" y="270" font-weight="700">+0,070</text></g></svg></div>
    <div class="two" style="align-items:stretch"><div class="box"><h3 style="font-size:42px">Hạn chế</h3><ul><li><b>Ngưỡng bộ chọn không dùng lại được</b> cho nguồn mới: xử lý 13,1% ảnh Mendeley so với 1,4%</li><li><b>Đổi nguồn ảnh chưa khắc phục được</b> nếu không có ảnh có nhãn của nguồn mới</li><li>Ảnh suy giảm chỉ là <b>mô phỏng</b>, chưa phải ảnh thật</li><li><b>1 seed</b> cho TrivialAugment hình học và lần lặp lại trên Mendeley; chỉ thử <b>Swin-Tiny</b></li></ul></div><div class="box"><h3 style="font-size:42px">Hướng phát triển</h3><ul><li><b>Hiệu chỉnh lại ngưỡng bộ chọn</b> theo nguồn mới</li><li><b>Gán nhãn ít ảnh vườn mới</b> rồi huấn luyện gộp (đã đạt 0,985), đo cần bao nhiêu ảnh là đủ</li><li><b>Kết hợp TrivialAugment với augmentation suy giảm</b>: mỗi cách mạnh ở một loại kiểu suy giảm</li><li><b>Thu ảnh thực địa kém chất lượng có nhãn</b>, chạy thêm seed và kiến trúc khác</li></ul></div></div>''',
           [],
           [['Từ các câu trả lời trên, nhóm em tổng kết kết quả, hạn chế và hướng phát triển của đồ án.'],
            ['Khung trên là những gì kết quả cho thấy, kèm biểu đồ thay đổi macro F1 ở bên phải.',
             'Xử lý ảnh chỉ tăng 0,017, và lợi ích chủ yếu đến từ việc làm nét ảnh mờ.',
             'Huấn luyện lại tăng 0,070, và trên kiểu chưa thấy vẫn tăng từ 0,024 đến 0,030.',
             'Đổi nguồn ảnh làm macro F1 giảm 0,21, nặng hơn mức giảm 0,093 do ảnh suy giảm.',
             'Trên bộ dữ liệu thứ hai, 4 trên 5 kết luận được lặp lại.'],
            ['Về hạn chế, thứ nhất, ngưỡng của bộ chọn không dùng lại được cho nguồn mới: trên Mendeley, bộ chọn xử lý 13,1% số ảnh, trong khi trên DurianLDD chỉ 1,4%.',
             'Thứ hai, việc đổi nguồn ảnh chưa khắc phục được nếu không có ảnh có nhãn của nguồn mới.',
             'Thứ ba, ảnh suy giảm trong đồ án là ảnh mô phỏng, chưa phải ảnh kém chất lượng chụp thật.',
             'Thứ tư, TrivialAugment hình học và lần lặp lại trên Mendeley mới chạy 1 seed, và các phương pháp mới được thử trên Swin-Tiny.'],
            ['Tương ứng với các hạn chế đó, nhóm em đề xuất bốn hướng phát triển.',
             'Một là hiệu chỉnh lại ngưỡng của bộ chọn theo từng nguồn ảnh mới.',
             'Hai là gán nhãn một ít ảnh của vườn mới rồi huấn luyện gộp với dữ liệu cũ, vì huấn luyện gộp đã đạt 0,985 trên Mendeley, đồng thời đo xem cần bao nhiêu ảnh là đủ.',
             'Ba là kết hợp TrivialAugment với augmentation suy giảm, vì TrivialAugment mạnh hơn trên kiểu chưa thấy, còn augmentation suy giảm mạnh hơn trên kiểu đã thấy.',
             'Bốn là thu thập ảnh thực địa kém chất lượng có nhãn, đồng thời chạy thêm seed và thêm kiến trúc khác.']]))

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
           [['Đây là các tài liệu tham khảo chính được nhắc đến trong bài trình bày.',
             'Danh sách đầy đủ có trong báo cáo của nhóm em.']]))

SLIDES.append(cover('Cảm ơn', 'Kết thúc', '''  <div class="thanks">
    <div>Cảm ơn thầy và các bạn đã lắng nghe</div>
    <p>Nhóm 6: Vũ Thị Ngọc Mai, Lê Hoàng Thái<br>Mã nguồn: github.com/meo225/durian-leaf-disease-robustness</p>
  </div>''',
           [['Phần trình bày của nhóm em xin kết thúc tại đây.',
             'Nhóm em cảm ơn thầy và các bạn đã lắng nghe, và rất mong nhận được câu hỏi cũng như góp ý.'],
            ['<b>Câu hỏi có thể gặp</b>'],
            ['<b>Vì sao xử lý ảnh có mức tăng thấp?</b>',
             'Vì kỹ thuật có lợi cho kiểu suy giảm này lại gây hại cho kiểu khác, và ngay cả khi biết trước kiểu suy giảm, mức tăng cũng chỉ khoảng 0,02.'],
            ['<b>Vì sao không so trực tiếp 0,968 với 0,869?</b>',
             'Vì hai mô hình khác cấu hình huấn luyện, mốc đúng của huấn luyện lại là 0,898.'],
            ['<b>Con số 0,096 trong báo cáo trước đây là gì?</b>',
             'Đó là so giữa hai mô hình khác cấu hình và chỉ chạy một lần, so trong cùng cấu hình với 3 seed thì mức tăng là 0,070.'],
            ['<b>Nếu đưa ảnh thực tế hoàn toàn mới vào thì sao?</b>',
             'Macro F1 có thể giảm khoảng 0,21, nên cách hiệu quả nhất là gán nhãn thêm ảnh của vườn mới và huấn luyện cùng dữ liệu cũ.'],
            ['<b>Tập test có được dùng nhiều lần không?</b>',
             'Có, khi đo độ nhạy và khảo sát kỹ thuật xử lý, các lần mở được ghi ở manifests/SPLIT_PROTOCOL.md.',
             'Mô hình và ngưỡng đều chọn trên validation, nhưng nhóm em không xem tập test là hoàn toàn mới.'],
            ['<b>Tập test có ảnh hưởng đến thiết kế bộ chọn không?</b>',
             'Có một phần: danh sách kỹ thuật dựa trên khảo sát ở test, còn ngưỡng chỉ chọn trên validation, và trên Mendeley bộ chọn vẫn tăng khoảng 0,02.'],
            ['<b>Swin-Tiny có được chọn từ đầu không?</b>',
             'Không, ban đầu là ConvNeXt-Tiny, Swin-Tiny được thêm sau và chỉ chọn dựa trên validation với 3 lần chạy.'],
            ['<b>Vì sao dùng ảnh tuyết?</b>',
             'Các kiểu chưa thấy được chọn theo quy tắc cố định trước khi xem kết quả, nên có cả kiểu không thật sự hợp với vườn sầu riêng như tuyết.']]))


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
