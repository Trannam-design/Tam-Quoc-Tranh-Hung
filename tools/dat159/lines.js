// ---- v1.59 (Nam): many lines and little scenes for lending, wishes and requests; romantic or jealous, never explicit.
// They are only spoken by people who passed lendCheck / wedCheck (grown-ups). {w} woman, {h} officer, {r} ruler, {x} a third person.
const LINES = {
  // ---- an officer asks for one of the ruler's wives
  askNew: [
    'Từ hôm thấy {w} rót rượu trong tiệc, mạt tướng ăn không ngon, ngủ không yên. Xin chúa công cho nàng sang phủ một tháng!',
    'Mạt tướng không cần vàng bạc, chỉ xin được bầu bạn cùng {w} một tháng. Trận tới xin đi đầu!',
    'Người ta ban ngựa quý, ban gươm báu. Còn mạt tướng chỉ xin chúa công một người: {w}.',
    'Nghe {w} đàn một khúc mà lòng rối như tơ. Chúa công rộng lượng, hẳn không nỡ từ chối?',
    'Mạt tướng thô lỗ nói thẳng: mạt tướng mê {w} mất rồi. Cho mượn một tháng thôi, xong mạt tướng trả!',
    'Hoa đẹp trong vườn chúa công nhiều quá, cho mạt tướng ngắm riêng một đóa {w}, được chăng?',
    'Đêm qua mơ thấy {w}, sáng ra múa thương trật cả nhịp. Chúa công cứu mạt tướng với!',
    'Mạt tướng đã dọn sẵn phủ đệ, treo đèn hoa, chỉ thiếu {w}. Mong chúa công chuẩn cho.',
  ],
  askAgain: [
    'Tháng ở cùng {w} sao ngắn quá. Xin chúa công cho nàng sang thêm lần nữa!',
    'Phủ vắng {w}, rượu cũng nhạt. Mạt tướng lại đến làm phiền chúa công đây.',
    'Chiếc khăn {w} để quên, mạt tướng vẫn giữ. Cho mạt tướng được trả tận tay nàng.',
    '{w} hứa sẽ dạy mạt tướng nốt khúc đàn dang dở. Xin chúa công cho nàng giữ lời.',
    'Mạt tướng tưởng nguôi rồi, nào ngờ gặp lại {w} một thoáng lại bồi hồi như trước.',
  ],
  askLove: [
    'Đời này mạt tướng chỉ động lòng vì một mình {w}. Không dám giành với chúa công, chỉ xin một tháng.',
    'Thiên hạ bao nhiêu giai nhân, mắt mạt tướng chỉ thấy có {w}. Xin chúa công thương tình.',
    'Mạt tướng thề không cưới ai khác. Chỉ mong lâu lâu được gặp {w}, nghe nàng cười.',
    'Bao năm chinh chiến, thứ mạt tướng nhớ nhất là bóng {w} dưới trăng. Mong chúa công cho gặp lại.',
  ],
  askLow: [
    'Mạt tướng liều chết bao phen mà chưa từng được đoái hoài. Lần này chỉ xin {w} một tháng, chúa công cũng tiếc ư?',
    'Bên kia có người hứa hẹn với mạt tướng nhiều lắm. Chúa công cho {w} sang, mạt tướng sẽ không nghe họ nữa.',
    'Nói thật, lòng mạt tướng đã nguội. Họa chăng có {w} mới sưởi ấm lại được.',
    'Kẻ khác lập công thì được thưởng, còn mạt tướng thì sao? Cho {w} sang phủ, coi như chúa công còn nhớ tới mạt tướng.',
  ],
  askBook: [
    'Thần có bài thơ mới làm, chỉ {w} mới hiểu được. Xin cho nàng sang phủ cùng thần luận thơ một tháng.',
    'Sách vở đầy nhà mà lòng trống trải. Thần mạo muội xin {w} sang bầu bạn.',
    'Thần tính được thiên hạ, chỉ không tính được nụ cười của {w}. Mong chúa công tác thành.',
    'Kế hay cần tâm tĩnh, mà từ khi gặp {w}, tâm thần chẳng còn tĩnh nữa.',
  ],
  // ---- a faithful bachelor asks to marry
  wed: [
    'Mạt tướng một đời chỉ muốn nắm tay một người, người ấy là {w}. Xin chúa công tác hợp!',
    'Vàng bạc, chức tước mạt tướng không cầu. Chỉ cầu chúa công cho cưới {w}.',
    'Mạt tướng đã hứa với {w}, hết trận này sẽ rước nàng về. Xin chúa công làm chủ hôn!',
    'Mạt tướng chưa có gia thất, lòng này cũng chưa từng trao ai. Nay xin trao cả cho {w}.',
    '{w} khâu cho mạt tướng tấm áo trận. Từ hôm ấy mạt tướng đã biết phải cưới ai.',
    'Nếu được cùng {w} nên nghĩa phu thê, mạt tướng nguyện một lòng, không nhìn ai khác.',
  ],
  wedWidow: [
    '{w} đã chịu nhiều mất mát. Mạt tướng muốn che chở cho nàng đến cuối đời.',
    'Người đời ngại nàng từng có chồng, mạt tướng thì không. Xin cho mạt tướng cưới {w}.',
    'Nàng lẻ bóng, mạt tướng cũng cô đơn. Xin chúa công cho hai mái nhà thành một.',
  ],
  // ---- a woman asks to be with an officer
  wishSoft: [
    'Thiếp mạo muội… mỗi lần {h} ra trận, lòng thiếp đi theo mất một nửa. Xin cho thiếp sang phủ chàng một tháng.',
    'Thiếp đã thêu xong túi hương, muốn tự tay đeo cho {h}. Mong chúa công đừng cười.',
    'Nghe tiếng vó ngựa của {h} về, tim thiếp đập loạn. Thiếp không giấu nổi nữa rồi.',
    'Thiếp chỉ xin một tháng, nấu cho {h} bát canh nóng, thắp cho chàng ngọn đèn khuya.',
    'Đêm qua mưa lạnh, thiếp cứ lo {h} có đủ chăn ấm không. Hay để thiếp sang xem?',
    '{h} nhặt giúp thiếp cây trâm rơi, từ đó thiếp đánh rơi luôn cả lòng mình.',
  ],
  wishBold: [
    'Thiếp thích {h}, thích thì nói, không vòng vo. Cho thiếp sang phủ chàng một tháng!',
    '{h} thắng thiếp một hiệp trên thao trường. Thiếp muốn đấu lại, lần này ở phủ chàng.',
    'Nam nhi trong thiên hạ, chỉ {h} dám nhìn thẳng vào mắt thiếp. Thiếp chọn chàng!',
    'Chúa công chớ cản. Người như {h}, thiếp không lên tiếng trước thì kẻ khác giành mất.',
    'Cưỡi ngựa cùng {h} một vòng mà thiếp chưa muốn xuống. Xin một tháng để cưỡi cho thỏa.',
  ],
  wishWise: [
    'Thiếp đọc hết binh thư, hiểu hết mưu kế, chỉ chưa hiểu vì sao cứ nhớ {h}. Xin một tháng để tìm lời giải.',
    'Quân cờ thiếp đi nước nào cũng tính trước. Riêng với {h}, thiếp tình nguyện thua.',
    '{h} mượn sách của thiếp mãi chưa trả. Thiếp muốn sang đòi, tiện thể ở lại một tháng.',
    'Người hiểu ý thiếp không nhiều. Trò chuyện với {h} một đêm hơn đọc sách mười năm.',
  ],
  wishAgain: [
    'Tháng trước ở phủ {h}, thiếp cười nhiều hơn cả năm. Cho thiếp sang lần nữa, được không?',
    'Thiếp về rồi mà lòng còn để bên {h}. Chúa công cho thiếp sang lấy lại nhé?',
    'Tay {h} thô ráp mà ấm lắm. Thiếp vẫn nhớ.',
    '{h} gửi thư, chỉ có một chữ "nhớ". Thiếp cũng vậy, xin chúa công cho thiếp đi.',
    'Vườn nhà {h} có gốc mai thiếp trồng. Thiếp muốn sang xem hoa nở, và xem người.',
  ],
  wishWidow: [
    'Thiếp đã khóc đủ rồi. Bên {h}, lần đầu tiên thiếp muốn cười trở lại.',
    'Phòng không lạnh lẽo bao năm, chỉ ánh mắt {h} khiến thiếp thấy ấm.',
    'Người cũ là chuyện cũ. Nay lòng thiếp hướng về {h}, xin chúa công chuẩn cho.',
  ],
  wishWife: [
    'Thiếp là người của chúa công, không dám giấu: thiếp có lòng mến {h}. Xin một tháng rồi thiếp lại về bên người.',
    'Hậu cung đông vui, chúa công bận trăm việc. Cho thiếp sang phủ {h} một tháng, người đừng ghen nhé?',
    'Chúa công quý {h} như tay chân, thiếp cũng thấy chàng đáng quý. Để thiếp thay người chăm sóc {h} một tháng.',
    'Thiếp nói ra, chúa công giận cũng đành: ánh mắt {h} khiến thiếp xao xuyến mãi không thôi.',
  ],
  // ---- she is sent / the request is granted: her words
  goFirst: [
    'Ý chúa công, thiếp đã rõ. Thiếp cũng tò mò không biết {h} ngoài chiến trường là người thế nào.',
    '{h} nổi tiếng gan dạ, để xem chàng có dám nhìn thẳng thiếp không.',
    'Thiếp đi một tháng, chúa công nhớ giữ sức khỏe. Đừng quên thiếp đấy.',
    'Thiếp mang theo cây đàn. Phủ {h} chắc lâu rồi không có tiếng nhạc.',
    'Chàng ấy đỏ mặt khi thấy thiếp, chúa công có thấy không? Đáng yêu lắm.',
    'Thiếp sẽ khiến {h} một lòng vì chúa công. Người cứ tin ở thiếp.',
  ],
  goAgain: [
    'Lại sang phủ {h} à? Thiếp… không có ý kiến gì đâu ạ.',
    'Đường sang phủ {h}, thiếp nhắm mắt cũng đi được.',
    '{h} vẫn để dành phòng có cửa sổ trông ra vườn cho thiếp. Thiếp đi nhé.',
    'Lần này thiếp mang thêm áo ấm. Lần trước chàng cứ khoác áo choàng cho thiếp mãi.',
  ],
  goSulk: [
    'Chúa công lại để thiếp đi nữa ư? Thôi được, nhưng khi về người phải tự tay chải tóc cho thiếp.',
    'Thiếp đi. Biết đâu vắng thiếp một tháng, chúa công mới biết nhớ.',
    'Hậu cung đông người, vắng thiếp chắc người cũng chẳng hay. Thiếp sang phủ {h} đây.',
  ],
  goFight: [
    'Tốt! Thiếp đang thiếu người tập võ cùng. {h} đừng có nương tay.',
    'Thiếp mang theo cả đao. {h} mà lười luyện tập thì biết tay thiếp.',
    'Một tháng này, {h} đánh thắng thiếp thì thiếp rót rượu, thua thì chàng rót.',
  ],
  // ---- his words when she comes
  getNew: [
    'Tạ ơn chúa công! Từ nay chúa công chỉ đâu, đao này chém đó!',
    'Chúa công trao cả người thân yêu, mạt tướng còn tiếc gì cái mạng này!',
    'Ha ha! Mang rượu ngon ra đây! Đêm nay phủ ta có khách quý!',
    'Nàng đẹp hơn cả lời đồn… Mạt tướng, mạt tướng nói năng lộn xộn rồi.',
    'Người đâu, quét dọn sân vườn, thay rèm mới! Không được để {w} chê phủ ta quê mùa!',
    'Có {w} bên cạnh một tháng, mạt tướng đánh thêm mười trận cũng không mệt!',
  ],
  getAgain: [
    '{w} lại đến! Mạt tướng đếm từng ngày đấy.',
    'Phòng cũ vẫn để nguyên cho {w}, trà cũng đúng loại nàng thích.',
    'Chúa công hiểu lòng mạt tướng quá. Ơn này xin trả bằng thành trì!',
  ],
  getBored: [
    'Vẫn là {w} à? Cũng vui… nhưng hậu cung chúa công còn nhiều người khác mà.',
    'Mạt tướng cảm tạ. Lần sau, hay là chúa công cho đổi người khác được không?',
    'Hoa đẹp ngắm mãi cũng quen. Dù sao cũng tạ ơn chúa công.',
  ],
  getLove: [
    'Chỉ cần là {w}, đợi bao lâu mạt tướng cũng đợi được.',
    'Một tháng này mạt tướng không nhận tiệc tùng gì cả. Chỉ ở nhà với {w}.',
    'Chúa công cho mạt tướng gặp người trong lòng. Ơn này khắc cốt ghi tâm.',
    'Mạt tướng vụng về, chỉ biết đứng nhìn {w} cười. Thế là đủ rồi.',
  ],
  getLow: [
    'Hóa ra chúa công vẫn còn nhớ đến mạt tướng… Trước đây mạt tướng đã nghĩ sai rồi.',
    'Thư dụ dỗ của bên kia, mạt tướng đốt rồi. Chúa công yên lòng.',
    'Mạt tướng vốn định bỏ đi. Có {w} giữ lại, mạt tướng ở.',
  ],
  getBook: [
    'Trăng thanh, trà nóng, có {w} họa thơ. Đời thần còn mong gì hơn.',
    'Thần sẽ chép tặng {w} một tập thơ. Còn kế sách, thần dâng chúa công.',
    'Có {w} mài mực, bài hịch này thần viết một mạch là xong.',
  ],
  // ---- wedding granted
  wedYes: [
    'Mạt tướng xin lạy tạ chúa công! {w}, từ nay nhà của ta là nhà của nàng.',
    'Có {w} làm vợ, mạt tướng không cầu gì thêm. Mạng này là của chúa công!',
    'Rượu mừng hôm nay, mạt tướng kính chúa công chén đầu tiên!',
  ],
  wedBride: [
    'Thiếp đợi câu này của chàng lâu lắm rồi.',
    'Chàng mà nhìn cô nào khác, thiếp sẽ không tha đâu đấy.',
    'Từ nay chàng ra trận, nhớ rằng có người đợi ở nhà.',
    'Thiếp nguyện cùng chàng đi hết loạn thế này.',
  ],
  // ---- refused
  noAsk: [
    'Hừ! Chúa công tiếc một người đẹp mà không tiếc lòng tướng sĩ!',
    'Mạt tướng hiểu rồi… Mạt tướng xin cáo lui.',
    'Rượu hôm nay sao đắng thế này. Người đâu, rót nữa!',
    'Thôi, coi như mạt tướng chưa nói gì. Nhưng mạt tướng sẽ nhớ.',
    'Chúa công giữ kỹ quá. Mạt tướng có ăn mất nàng đâu!',
  ],
  noAskAgain: [
    'Lại không được! Lần trước cũng thế, lần này cũng thế. Chúa công coi mạt tướng là gì?',
    'Mạt tướng xin đã mấy lần, chúa công từ chối cả mấy lần. Lòng người có hạn thôi.',
  ],
  noLow: [
    'Được lắm. Nơi này không giữ mạt tướng, ắt có nơi khác giữ.',
    'Chúa công đã nói vậy, sau này đừng trách mạt tướng vô tình.',
    'Bên kia mở cửa đón, còn ở đây cửa đóng then cài. Mạt tướng đã biết phải nghĩ gì.',
  ],
  noLove: [
    'Mạt tướng không trách chúa công. Chỉ là… đêm nay chắc khó ngủ.',
    'Không được ở bên {w}, thì mạt tướng vẫn đợi. Đợi cả đời cũng được.',
    'Mạt tướng xin nhận lệnh. Mong chúa công đối xử tốt với {w}.',
  ],
  noWish: [
    'Thiếp biết rồi. Túi hương này, thiếp cất đi vậy.',
    'Chúa công nỡ lòng nào… Thiếp đã phải lấy hết can đảm mới dám nói.',
    'Không sao, thiếp chỉ khóc một lúc là hết thôi.',
    'Thiếp đứng từ xa nhìn {h} vậy. Nhìn thôi thì chúa công không cấm chứ?',
  ],
  noWishBold: [
    'Chúa công cấm được chân thiếp, không cấm được lòng thiếp!',
    'Hừ! Ra thao trường thôi. Hôm nay ai đứng gần thiếp thì liệu hồn!',
    'Không cho thì thôi. Nhưng đừng mong thiếp cười với người trong tháng này.',
  ],
  noWishWife: [
    'Chúa công ghen ư? Vậy thì tối nay người phải ở lại cung của thiếp.',
    'Người giữ thiếp bên mình mà lại chẳng mấy khi ghé qua. Thiếp giận đấy.',
    'Thiếp nghe lời chúa công. Nhưng đêm nay xin người đừng đến gõ cửa.',
  ],
  // ---- coming home (one short remark in the monthly report)
  back: [
    '"Chúa công có nhớ thiếp không?"', '"Phủ {h} vui lắm, nhưng thiếp vẫn nhớ nhà."', '"{h} nói sẽ vì chúa công mà đánh trận tới."', '"Chàng tiễn thiếp đến tận cổng thành, mãi không chịu về."',
    '"Thiếp về rồi. Có ai chiếm chỗ của thiếp chưa?"', '"{h} say rượu là hát, mà hát dở lắm!"', '"Thiếp mang về cho chúa công vò rượu quý của {h}."',
  ],
  tired: [
    '"Thiếp mệt lắm rồi, cho thiếp nghỉ ngơi ít lâu."', '"{h} khỏe như hổ, thiếp theo không kịp."', '"Lưng thiếp mỏi nhừ, nhưng tay đao đã vững hơn trước."',
    '"Suốt tháng không được một đêm ngon giấc. Chúa công đừng hỏi nữa…"', '"Để thiếp ngủ ba ngày đã, chuyện gì tính sau."',
  ],
  // ---- somebody is jealous
  jealMan: [
    '{x} nghe tin, đập vỡ chén rượu: "Sao lại là {h} mà không phải ta?"', '{x} đứng ngoài cổng phủ {h} cả buổi rồi lặng lẽ bỏ về.', '{x} cười gượng: "{h} tốt số thật."',
    '{x} hẹn {h} ra thao trường, ra đòn nặng tay hơn mọi khi.', '{x} uống một mình đến sáng, miệng gọi tên {w}.',
  ],
  jealEx: [
    'Chồng cũ {x} quay mặt đi khi kiệu của {w} ngang qua.', '{x} nhìn theo kiệu {w}, tay nắm chặt chuôi kiếm.', '{x}, chồng cũ của {w}, đêm ấy không ngủ được.',
  ],
  jealWife: [
    '{x}, vợ {h}, khóa cửa phòng: "Chàng ngủ ngoài thư phòng một tháng đi!"', '{x} vợ {h} rót trà mời {w}, cười mà mắt không cười.', '{x}, vợ {h}, ôm chăn sang phòng khác, cả tháng không nói một lời.',
  ],
  jealCourt: [
    '{x} che quạt cười: "Muội muội đi rồi, chúa công chỉ còn nhìn ta."', '{x} hờn dỗi: "Sao không ai xin mượn ta? Ta kém {w} chỗ nào?"', '{x} thở dài: "{w} đi rồi, lấy ai đánh cờ với ta."',
    '{x} ghé tai {w}: "Về nhớ kể hết cho ta nghe đấy."',
  ],
};
// the same pair does not hear the same line two months in a row
const lineOf = (D, st, key, q, x) => { const L = LINES[key], r = st.factions[st.officers[q.w].fac]?.ruler, n = id => D.officers[id]?.n || ''; return L[(Math.floor(hash01(q.w + q.h + key) * L.length) + st.turn) % L.length].replaceAll('{w}', n(q.w)).replaceAll('{h}', n(q.h)).replaceAll('{r}', n(r)).replaceAll('{x}', n(x)); };
const bookish = (D, st, id) => stat(D, id, 'STR') < 60 && Math.max(stat(D, id, 'INT'), stat(D, id, 'GOV')) >= 70;
const oneOf = (st, q, L) => L[Math.floor(hash01(q.w + q.h + st.turn) * L.length)];
const met = (st, q) => (st.officers[q.h].was || []).includes(q.w);
const widowed = (st, w) => !husbandOf(st, w) && !!st.mar?.[w];
// the request itself
function askLine(D, st, q) {
  const H = st.officers[q.h];
  if (q.mode === 'wed') return lineOf(D, st, widowed(st, q.w) ? 'wedWidow' : 'wed', q);
  if (q.mode === 'wish') {
    const K = [hasTrait(D, q.w, 'anh') ? 'wishBold' : stat(D, q.w, 'INT') >= 72 ? 'wishWise' : 'wishSoft'];
    if (met(st, q)) K.push('wishAgain', 'wishAgain'); else if (widowed(st, q.w)) K.push('wishWidow');
    if (husbandOf(st, q.w) === st.factions[st.officers[q.w].fac].ruler) K.push('wishWife');
    return lineOf(D, st, oneOf(st, q, K), q);
  }
  return lineOf(D, st, (H.loy ?? 100) < 55 ? 'askLow' : isFaithful(D, q.h) ? (met(st, q) ? 'askLove' : 'askNew') : met(st, q) ? 'askAgain' : bookish(D, st, q.h) ? 'askBook' : 'askNew', q);
}
// answers: [[who speaks, line], …], a speaker of null is the narrator. Call it before the effects are applied.
function yesLines(D, st, q) {
  if (q.mode === 'wed') return [[q.h, lineOf(D, st, 'wedYes', q)], [q.w, lineOf(D, st, 'wedBride', q)]];
  const H = st.officers[q.h], W = st.officers[q.w], again = met(st, q), mine = husbandOf(st, q.w) === st.factions[W.fac].ruler, love = isFaithful(D, q.h);
  const his = (H.loy ?? 100) < 55 ? 'getLow' : love ? (again ? 'getLove' : 'getNew') : H.was?.[0] === q.w ? 'getBored' : again ? 'getAgain' : bookish(D, st, q.h) ? 'getBook' : 'getNew', out = [];
  if (q.mode !== 'wish' && mine) {   // in a wish she has just spoken for herself
    const her = [again ? 'goAgain' : 'goFirst']; if (!again && hasTrait(D, q.w, 'anh')) her.push('goFight', 'goFight'); if ((W.rw || 0) >= 4 || W.gr) her.push('goSulk');
    out.push([q.w, lineOf(D, st, oneOf(st, q, her), q)]);
  }
  out.push([q.h, lineOf(D, st, his, q)]);
  const j = jealousOf(D, st, q); if (j) out.push([null, j]);
  return out;
}
const noLines = (D, st, q) => {
  const o = st.officers[q.h];
  if (q.mode !== 'wish') return [[q.h, lineOf(D, st, (o.loy ?? 100) < 55 ? 'noLow' : isFaithful(D, q.h) ? 'noLove' : o.gr ? 'noAskAgain' : 'noAsk', q)]];
  return [[q.w, lineOf(D, st, husbandOf(st, q.w) === st.factions[st.officers[q.w].fac].ruler ? 'noWishWife' : hasTrait(D, q.w, 'anh') ? 'noWishBold' : 'noWish', q)]];
};
// who minds: his wife, a man who was with her before, her former husband, or another lady at court (grown-ups only)
function jealousOf(D, st, q) {
  const f = st.officers[q.w].fac, R = st.factions[f].ruler, W = st.officers[q.w], here = x => x && x !== q.h && x !== q.w && x !== R && st.officers[x]?.st === 'active' && st.officers[x].fac === f && ageOf(D, st, x) >= WED.age, L = [];
  const wife = wivesOf(st, q.h).find(here); if (wife) L.push(['jealWife', wife]);
  const man = (W.was || []).find(here); if (man) L.push(['jealMan', man]);
  const ex = here(W.exh) && W.exh; if (ex) L.push(['jealEx', ex]);
  const lady = wivesOf(st, R).filter(here); if (lady.length && husbandOf(st, q.w) === R) L.push(['jealCourt', oneOf(st, q, lady)]);
  if (!L.length || hash01(q.h + q.w + st.turn + 'j') > 0.7) return '';
  const [k, x] = oneOf(st, q, L); return lineOf(D, st, k, q, x);
}
