"""
Main application file for SimulationCraft Web Interface
"""
from flask import Flask, render_template, request, jsonify
import logging
from config import (FIGHT_STYLES, ITERATION_OPTIONS, ERROR_OPTIONS,
                   ENHANCEMENT_OPTIONS, SLOT_NAMES, CLASS_MAPPING, SPEC_MAPPING)
from services.parser import CharacterParser
from services.simulator import Simulator
from services.processor import DataProcessor
from models.gear import GearSet
from models.simulation import SimulationConfig
from models.database import Database


# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)

# Initialize services
parser = CharacterParser()
simulator = Simulator()
processor = DataProcessor()
db = Database()


def extract_character_info(character_data):
    """Extract basic character information from data"""
    character_name = "Unknown"
    class_name = "Unknown"
    spec = "Unknown"

    lines = character_data.split('\n')
    for line in lines:
        if '=' in line and not line.startswith('#'):
            parts = line.split('=', 1)
            key = parts[0].strip()
            value = parts[1].strip()

            # Extract character name
            if key in ['death_knight', 'demon_hunter', 'druid', 'hunter',
                      'mage', 'monk', 'paladin', 'priest', 'rogue',
                      'shaman', 'warlock', 'warrior']:
                character_name = value.strip('"')
                class_name = CLASS_MAPPING.get(key, key)

            # Extract spec
            elif key == 'spec':
                spec = SPEC_MAPPING.get(value, value)

    return character_name, class_name, spec


@app.route('/')
def index():
    """Main page route"""
    # Sample data for demonstration
    sample_data = '''# Люблюподвалы - Vengeance - 2025-11-23 11:07 - EU/Howling Fjord
# SimC Addon 11.2.0-03
# WoW 11.2.5.64502, TOC 110205
# Requires SimulationCraft 1000-01 or newer

demonhunter="Люблюподвалы"
level=80
race=night_elf
region=eu
server=howling_fjord
role=tank
professions=enchanting=1/
spec=vengeance
# loot_spec=vengeance

talents=CUkAVVFIvriGAPx6R1rEiLo2cCAmZMmZMMjMzMMDzMbjxMsNDzMmZMY2mZmNzMmZYGAAAAmtZwwYZhJZwMzgF

# Saved Loadout: 2
# talents=CUkAVVFIvriGAPx6R1rEiLo2cCAmZMmZMMDmZGmhZmtxYG2mhZGzMGMbzMzmZGzMMDAAAAz2MYYsswADmZGsA
# Saved Loadout: рейд
# talents=CUkAVVFIvriGAPx6R1rEiLo2cCAGMzMjhZwMzYmhxsNzgx2Mm5BGmBzMbzMjHYmZbmBDAAAAwysYGDzCjBmZGjN
# Saved Loadout: 3211
# talents=CUkAVVFIvriGAPx6R1rEiLo2cCAmZMmZMMDmZGmhZmtxYG2mhZGzMGMbzMDzMmZMzAAAAwsNDGGLLMwgZmBLA

# Лютый скальп огнедышащей гончей (730)
head=,id=237691,gem_id=213479,bonus_id=12231/10390/6652/12676/12365/13446/1540/10255
# Усилитель с изысканной резьбой (704)
neck=,id=185842,gem_id=213743/213485,bonus_id=10390/6652/10383/10879/10396/12353/10016/10255
# Лютые рогощитки огнедышащей гончей (730)
shoulder=,id=237689,bonus_id=6652/10390/12233/12675/13446/1540/10255
# Повязки реши (730)
back=,id=235499,enchant_id=7409,gem_id=238045,bonus_id=12401/9893/12258
# Лютые повязки огнедышащей гончей (710)
chest=,id=237694,enchant_id=7364,bonus_id=6652/10390/12229/12676/12355/1520/10255
# Несокрушимые обвязки грозы жуков (704)
wrist=,id=221157,enchant_id=7391,gem_id=213458,bonus_id=10390/40/12365/12239/10383/12353/3196/10255
# Перчатки пугающего сосредоточения (704)
hands=,id=178832,bonus_id=10390/6652/12239/10383/12353/10013/10255
# Боевой пояс с руническим клеймом (720)
waist=,id=219331,bonus_id=10421/9633/8902/9627/12053/11109/8960/8791/12050/12921,crafted_stats=49/32,crafting_quality=5
# Лютые поножи из шкуры огнедышащей гончей (730)
legs=,id=237690,enchant_id=7601,bonus_id=6652/10390/12232/12676/13446/1540/10255
# Сапоги стойкого стража (704)
feet=,id=221120,enchant_id=7424,bonus_id=10390/6652/12239/10383/12353/3196/10255
# Кольцо паноплии (704)
finger1=,id=246281,enchant_id=7340,gem_id=213470/213470,bonus_id=10390/6652/10383/10879/10396/12353/10016/10255
# Печатка взрывающихся звезд (704)
finger2=,id=185813,enchant_id=7340,gem_id=213485/213485,bonus_id=10390/6652/10383/10879/10396/12353/10016/10255
# Фолиант благочестия Света (704)
trinket1=,id=219309,bonus_id=10390/6652/10383/12353/3196/10255
# Импровизированный сефориевый стимулятор (730)
trinket2=,id=232541,bonus_id=10390/6652/10383/13446/1566/10255
# Выкованный навеки боевой клинок (727)
main_hand=,id=222441,enchant_id=7439,bonus_id=10421/9633/8902/9627/8791/12050/12053/11300/8960/13468,crafted_stats=40/49,crafting_quality=5
# Ветренный разрезатель парусов (710)
off_hand=,id=221144,enchant_id=7439,bonus_id=10390/42/10384/12355/3202/10255

### Gear from Bags
#
# Шепчущая маска (701)
# head=,id=221163,bonus_id=12352/10390/6652/12921/12239/10383/3193/10255
#
# Венец абсолютной власти (688)
# head=,id=246283,bonus_id=12292/6652/12921/12239/10383/11215/10000/10255
#
# Амулет мастерства земельников (675)
# neck=,id=215136,gem_id=213743/213485,bonus_id=10421/9633/8902/10879/10396/9627/12040/8790/12043,crafted_stats=32/40,crafting_quality=5
#
# Амулет мастерства земельников (681)
# neck=,id=215136,gem_id=213743/213458,bonus_id=10421/9633/8902/10879/10396/9627/12040/8791/12043/12373,crafted_stats=49/32,crafting_quality=5
#
# Кабошон рода Бесконечности (701)
# neck=,id=185820,bonus_id=12352/10390/6652/10395/10392/10383/10013/10255
#
# Эполеты подрезанных крыльев (701)
# shoulder=,id=221148,bonus_id=12352/10390/6652/12239/10383/3193/10255
#
# Лютые рогощитки огнедышащей гончей (707)
# shoulder=,id=237689,bonus_id=6652/10390/12233/12675/12354/1517/10255
#
# Жилет преломленных теней (701)
# chest=,id=246273,bonus_id=12352/10390/6652/12239/10383/10010/10255
#
# Фрактальный жилет Со'азми (701)
# chest=,id=185786,bonus_id=12352/10390/40/12239/10383/10013/10255
#
# Усиленный жилет из шкуры прыгуаны (701)
# chest=,id=242482,bonus_id=12352/10390/6652/12239/10383/3193/10255
#
# Хауберк земной кузни с символом лихорадочного света (603)
# chest=,id=224617,bonus_id=11944/6652/1698/10844/1530/10254
#
# Непробиваемые деловые латы (642)
# chest=,id=221069,bonus_id=11979/43/11964/10383/11215/3134/10255
#
# Реактор душ торговца Скверной (684)
# chest=,id=229319,enchant_id=7364,bonus_id=11958/10390/43/12178/12376/1533/10255
#
# Несокрушимые обвязки грозы жуков (701)
# wrist=,id=221157,bonus_id=12352/10390/43/12921/12239/10383/3193/10255
#
# Наручи автономной классификации (681)
# wrist=,id=185817,bonus_id=12290/6652/12921/12239/10383/11215/9993/10255
#
# Наручи автономной классификации (691)
# wrist=,id=185817,bonus_id=12293/10389/42/12921/12239/10383/10003/10255
#
# Обмотки из потревоженных водорослей (684)
# wrist=,id=234499,enchant_id=7391,gem_id=213458,bonus_id=10390/6652/11964/10383/12055/12376/1533/10255
#
# Несокрушимые обвязки грузы жуков (704)
# wrist=,id=221157,enchant_id=7391,bonus_id=10390/6652/12921/12239/10383/12353/3196/10255
#
# Перчатки пугающего сосредоточения (701)
# hands=,id=178832,bonus_id=12352/10390/6652/12239/10383/10010/10255
#
# Загребатели торговца Скверной (684)
# hands=,id=229317,bonus_id=10356/11959/6652/12179/12376/1533/10255
#
# Антикоррозийные перчатки (684)
# hands=,id=159305,bonus_id=10390/6652/11964/10383/12376/11365/10255
#
# Перчатки с кастетом (691)
# hands=,id=185791,bonus_id=12293/10390/6652/12239/10383/10003/10255
#
# Захваты подавляющего избиения (642)
# hands=,id=178798,bonus_id=11979/6652/11964/10383/11215/9951/10255
#
# Долговечный Информационный Сверхбезопасный Контейнер (701)
# waist=,id=245964,gem_id=213491,bonus_id=12533/1489,titan_disc_id=1236109
#
# Лютые поножи из шкуры огнедышащей гончей (704)
# legs=,id=237690,enchant_id=7601,bonus_id=6652/10390/12353/12232/12676/1514
#
# Бофорты пыльценоса (642)
# legs=,id=221065,bonus_id=11979/6652/11964/10383/11215/3134/10255
#
# Штаны буйного гуляки (642)
# legs=,id=158350,bonus_id=11979/6652/11964/10383/11215/10050/10255
#
# Бездонные сапоги торговца Скверной (684)
# feet=,id=229318,enchant_id=7421,bonus_id=6652/12376/10356/8095/1533
#
# Шнурованные логовоходы (671)
# feet=,id=237524,bonus_id=6652/12239/10353/12283/11215/1481/10255
#
# Сапоги обратного превращения (688)
# feet=,id=246280,bonus_id=12292/6652/12239/10383/11215/10000/10255
#
# Сапоги последней гонки (649)
# feet=,id=228876,bonus_id=6652/11964/11985/11215/1498/10255
#
# Сапоги стойкого стража (697)
# feet=,id=221120,bonus_id=10390/6652/12239/10383/12295/3189/10255
#
# Кольцо за 85 лет службы (655)
# finger1=,id=221198,bonus_id=11987/10390/6652/10394/10392/10383/3147/10255
#
# Бриллиант "Джастор" (671)
# finger1=,id=231265,enchant_id=7334,gem_id=213458/213458,bonus_id=6652/10355/12372/1520/10255/10879/10396
#
# Кольцо истового служителя (701)
# finger1=,id=221136,enchant_id=7340,gem_id=213485/213485,bonus_id=12352/10390/6652/10383/3193/10255/10879/10396
#
# Шепот К'ареша (704)
# finger1=,id=242491,bonus_id=10390/6652/10395/10392/10383/12353/3196/10255
#
# Перстень Цирци (658)
# finger1=,id=228411,enchant_id=7340,gem_id=228638/228639/228640,bonus_id=12028/1511
#
# Печатка взрывающихся звезд (701)
# finger1=,id=185813,bonus_id=12352/10390/6652/10394/10393/10383/10013/10255
#
# Кольцо Зачумленного (684)
# finger1=,id=221197,enchant_id=7334,gem_id=213458/213458,bonus_id=10390/6652/10383/10879/10396/12376/3176/10255
#
# Кольцо за 85 лет службы (684)
# finger1=,id=221198,enchant_id=7334,gem_id=213458/213458,bonus_id=10390/6652/10383/12376/3176/10255/10879/10396
#
# Печатка клятвы на крови (671)
# finger1=,id=178871,enchant_id=7473,gem_id=213485/213485,bonus_id=10390/6652/10383/10879/10396/12372/9980/10255
#
# Перстень приората (671)
# trinket1=,id=219308,bonus_id=10390/6652/10383/12372/3163/10255
#
# Ремонтный свисток Векси (649)
# trinket1=,id=230019,bonus_id=6652/11985/11215/1498/10255
#
# Фолиант благочестия Света (684)
# trinket1=,id=219309,bonus_id=10390/6652/10383/12376/3176/10255
#
# Синергичный хмелегенератор (642)
# trinket1=,id=219299,bonus_id=11979/6652/10383/11215/3134/10255
#
# Тайный прием Со'леи (701)
# trinket1=,id=190958,bonus_id=12352/10390/10383/10013/10255
#
# Импровизированный сефориевый стимулятор (684)
# trinket1=,id=232541,bonus_id=10390/10383/12376/1520/10255
#
# Эдикт жнеца (704)
# trinket1=,id=219317,bonus_id=10390/6652/10383/12353/3196/10255
#
# Грязь гулкого ритуала (684)
# trinket1=,id=232543,bonus_id=10390/6652/10383/12376/1520/10255
#
# Тайный прием Со'леи (704)
# trinket1=,id=190958,bonus_id=10390/6652/10383/12353/10016/10255
#
# Проклятый каменный идол (704)
# trinket1=,id=246344,bonus_id=10390/6652/10383/12353/1576/10255
#
# Перстень приората (707)
# trinket1=,id=219308,bonus_id=12356/10390/6652/10383/3199/10255
#
# Тикающий мешок ужаса (704)
# trinket1=,id=190652,bonus_id=10390/6652/10383/12353/10016/10255
#
# Железа бесконечного роя (694)
# trinket1=,id=219316,bonus_id=12350/10390/6652/10383/3186/10255
#
# Алмазный сердечник Бездны (675)
# trinket1=,id=242392,bonus_id=6652/10353/12284/11215/1485/10255
#
# Край горизонта событий (694)
# main_hand=,id=185819,bonus_id=12350/10390/6652/10384/10006/10255
#
# Звуковой БУМ!-еранг (701)
# main_hand=,id=234491,bonus_id=12352/10390/6652/10384/1550/10255
#
# Край горизонта событий (701)
# main_hand=,id=185819,bonus_id=12352/10390/6652/10384/10013/10255
#
# Коллапсирующие фазовые клинки (704)
# main_hand=,id=237727,enchant_id=7439,bonus_id=6652/10354/12297/1514/10255
#
# Звуковой БУМ!-еранг (684)
# main_hand=,id=234491,enchant_id=7460,bonus_id=10390/6652/10384/12376/1533/10255
#
# Кумир толпы (678)
# main_hand=,id=228904,enchant_id=7463,bonus_id=40/10356/11996/1527/10255
#
# Защитник грузов (684)
# off_hand=,id=185811,bonus_id=12291/6652/10383/11215/9996/10255
#
# Боевой клинок Аззинота (156)
# off_hand=,id=32838,bonus_id=9266,drop_level=30

### Additional Character Info
#
# catalyst_currencies=3269:5/2813:8/3116:8
#
# upgrade_currencies=c:3284:26/c:3290:296/c:3288:3/c:3286:15/c:3008:1046/i:228338:1/i:230906:1/i:231756:3/i:211296:10
#
# slot_high_watermarks=0:730:730/1:704:707/2:730:730/3:710:717/4:720:720/5:730:730/6:730:730/7:704:704/8:704:704/9:704:704/10:707:707/11:730:730/12:0:710/13:0:694/14:727:727/15:710:710/16:156:694
#
# upgrade_achievements=19577/19578/19579/40107/40115/40118/40942/40943/40944/40945/41886/41887/41888

# Checksum: c9fff5fb'''

    return render_template('index.html',
                          sample_data=sample_data,
                          fight_styles=FIGHT_STYLES,
                          iterations=ITERATION_OPTIONS,
                          errors=ERROR_OPTIONS,
                          enhancements=ENHANCEMENT_OPTIONS,
                          slot_names=SLOT_NAMES,
                          class_mapping=CLASS_MAPPING,
                          spec_mapping=SPEC_MAPPING)


@app.route('/parse_items', methods=['POST'])
def parse_items():
    """Parse character data and return list of items and talents"""
    try:
        character_data = request.form.get('character_data', '').strip()
        if not character_data:
            return jsonify({'error': 'Character data is required'}), 400

        # Parse character data using service
        character = parser.parse_character_data(character_data)

        return jsonify({
            'items': [item.to_dict() for item in character.items],
            'talents': character.talents,
            'loadouts': character.loadouts,
            'bag_items': character.bag_items
        })
    except Exception as e:
        logger.error(f"Error parsing items: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/simulate', methods=['POST'])
def simulate():
    """Run simulations for multiple gear sets"""
    try:
        character_data = request.form.get('character_data', '').strip()
        fight_style = request.form.get('fight_style', 'Patchwerk')
        iterations = request.form.get('iterations', '5000')
        target_error = request.form.get('target_error', '0.2')
        custom_options = request.form.get('custom_options', '').strip()

        # Validate character data
        if not character_data:
            return jsonify({'error': 'Character data is required'}), 400

        if not simulator.validate_character_data(character_data):
            return jsonify({'error': 'Character data too large (max 5MB)'}), 400

        # Get gear sets
        gear_sets = []
        set_count = int(request.form.get('set_count', 0))

        if set_count == 0:
            return jsonify({'error': 'At least one gear set is required'}), 400

        for i in range(set_count):
            set_name = request.form.get(f'set_name_{i}', f'Set {i+1}')
            enhancement_slots = request.form.getlist(f'enhancement_slots_{i}')
            enhancement_types = request.form.getlist(f'enhancement_types_{i}')
            item_replacements = request.form.getlist(f'item_replacements_{i}')
            item_replacement_data = request.form.getlist(f'item_replacement_data_{i}')
            talents = request.form.get(f'talents_{i}', '')

            # Create replacement dictionary
            replacements = {}
            for j, slot in enumerate(item_replacements):
                if j < len(item_replacement_data):
                    replacements[slot] = item_replacement_data[j]

            gear_sets.append(GearSet(
                name=set_name,
                enhancements=dict(zip(enhancement_slots, enhancement_types)),
                replacements=replacements,
                talents=talents
            ))

        # Extract character info for history
        character_name, class_name, spec = extract_character_info(character_data)

        # Run simulations for each gear set
        results = []
        for gear_set in gear_sets:
            processed_character_data = gear_set.process_character_data(character_data)

            # Create simulation config
            config = SimulationConfig(
                fight_style=fight_style,
                iterations=iterations,
                target_error=target_error,
                custom_options=custom_options
            )

            try:
                result = simulator.run_simulation(processed_character_data, config)
                results.append({
                    'set_name': gear_set.name,
                    'dps': {
                        'mean': result.dps.mean,
                        'min': result.dps.min,
                        'max': result.dps.max
                    },
                    'talents': gear_set.talents
                })
            except Exception as e:
                logger.error(f"Simulation failed for set {gear_set.name}: {str(e)}")
                return jsonify({'error': f'Simulation failed for set {gear_set.name}: {str(e)}'}), 500

        # Process data for user-friendly output
        processed_data = processor.process_comparison_results(
            results, fight_style, iterations, target_error
        )

        # Save to history
        try:
            db.save_simulation(
                character_name=character_name,
                class_name=class_name,
                spec=spec,
                fight_style=fight_style,
                iterations=int(iterations),
                target_error=float(target_error),
                results=results,
                character_data=character_data
            )
        except Exception as e:
            logger.error(f"Failed to save to history: {str(e)}")

        logger.info("All simulations completed successfully")
        return jsonify({
            'summary': processed_data.summary,
            'results': processed_data.results
        })

    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        return jsonify({'error': f'Unexpected error: {str(e)}'}), 500


@app.route('/history')
def get_history():
    """Get simulation history"""
    try:
        simulations = db.get_simulations(limit=50)
        return jsonify({'simulations': simulations})
    except Exception as e:
        logger.error(f"Error getting history: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/history/<int:simulation_id>')
def get_history_item(simulation_id):
    """Get specific simulation from history"""
    try:
        simulation = db.get_simulation(simulation_id)
        if simulation:
            return jsonify({'simulation': simulation})
        else:
            return jsonify({'error': 'Simulation not found'}), 404
    except Exception as e:
        logger.error(f"Error getting history item: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/history/<int:simulation_id>', methods=['DELETE'])
def delete_history_item(simulation_id):
    """Delete simulation from history"""
    try:
        deleted = db.delete_simulation(simulation_id)
        if deleted:
            return jsonify({'success': True})
        else:
            return jsonify({'error': 'Simulation not found'}), 404
    except Exception as e:
        logger.error(f"Error deleting history item: {str(e)}")
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, threaded=True)
