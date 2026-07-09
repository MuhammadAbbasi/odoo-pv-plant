# -*- coding: utf-8 -*-
from odoo import models, fields, api
import base64
import struct
import io


class SopralluogoFotoAllegati(models.Model):
    _name = 'sopralluogo.foto.allegati'
    _description = 'Foto e Allegati Sopralluogo'
    _order = 'data_creazione desc'

    verbale_id = fields.Many2one('sopralluogo.verbale', string='Riferimento Sopralluogo', readonly=True, ondelete='cascade')
    allegato = fields.Binary(string='Allegato', attachment=True)
    allegato_nome = fields.Char(string='Nome File')
    name = fields.Char(string='Nome')
    localita = fields.Char(string='Localita')
    gps_lat = fields.Float(string='Latitudine GPS', digits=(10, 7))
    gps_lon = fields.Float(string='Longitudine GPS', digits=(10, 7))
    nota_esplicativa = fields.Text(string='Nota Esplicativa')
    data_creazione = fields.Datetime(string='Data Creazione', default=fields.Datetime.now, readonly=True)

    @api.onchange('allegato')
    def _onchange_allegato_gps(self):
        """Tenta di estrarre coordinate GPS dai metadati EXIF dell'immagine."""
        if not self.allegato:
            return
        try:
            img_data = base64.b64decode(self.allegato)
            lat, lon = self._extract_gps_from_exif(img_data)
            if lat is not None and lon is not None:
                self.gps_lat = lat
                self.gps_lon = lon
        except Exception:
            pass

    def _extract_gps_from_exif(self, img_data):
        """Estrae coordinate GPS dai dati EXIF JPEG."""
        try:
            if img_data[:2] != b'\xff\xd8':
                return None, None
            offset = 2
            while offset < len(img_data) - 4:
                marker = img_data[offset:offset+2]
                if marker == b'\xff\xe1':
                    length = struct.unpack('>H', img_data[offset+2:offset+4])[0]
                    segment = img_data[offset+4:offset+2+length]
                    if segment[:6] == b'Exif\x00\x00':
                        return self._parse_exif_gps(segment[6:])
                    break
                elif marker[0:1] == b'\xff' and marker[1:2] not in [b'\xe0', b'\xe1']:
                    break
                length = struct.unpack('>H', img_data[offset+2:offset+4])[0]
                offset += 2 + length
        except Exception:
            pass
        return None, None

    def _parse_exif_gps(self, exif_data):
        """Parse basic EXIF GPS IFD."""
        try:
            if exif_data[:2] == b'II':
                endian = '<'
            elif exif_data[:2] == b'MM':
                endian = '>'
            else:
                return None, None

            ifd_offset = struct.unpack(endian + 'I', exif_data[4:8])[0]
            num_entries = struct.unpack(endian + 'H', exif_data[ifd_offset:ifd_offset+2])[0]

            gps_ifd_offset = None
            for i in range(num_entries):
                entry_offset = ifd_offset + 2 + i * 12
                tag = struct.unpack(endian + 'H', exif_data[entry_offset:entry_offset+2])[0]
                if tag == 0x8825:  # GPSInfo tag
                    gps_ifd_offset = struct.unpack(endian + 'I', exif_data[entry_offset+8:entry_offset+12])[0]
                    break

            if gps_ifd_offset is None:
                return None, None

            num_gps = struct.unpack(endian + 'H', exif_data[gps_ifd_offset:gps_ifd_offset+2])[0]
            gps_tags = {}
            for i in range(num_gps):
                entry_offset = gps_ifd_offset + 2 + i * 12
                tag = struct.unpack(endian + 'H', exif_data[entry_offset:entry_offset+2])[0]
                type_ = struct.unpack(endian + 'H', exif_data[entry_offset+2:entry_offset+4])[0]
                count = struct.unpack(endian + 'I', exif_data[entry_offset+4:entry_offset+8])[0]
                value_offset = struct.unpack(endian + 'I', exif_data[entry_offset+8:entry_offset+12])[0]
                gps_tags[tag] = (type_, count, value_offset)

            def read_rational(offset):
                num = struct.unpack(endian + 'I', exif_data[offset:offset+4])[0]
                den = struct.unpack(endian + 'I', exif_data[offset+4:offset+8])[0]
                return num / den if den != 0 else 0

            def dms_to_dd(offset):
                d = read_rational(offset)
                m = read_rational(offset + 8)
                s = read_rational(offset + 16)
                return d + m/60 + s/3600

            lat = lon = None
            if 2 in gps_tags:  # GPSLatitude
                lat = dms_to_dd(gps_tags[2][2])
                if 1 in gps_tags:  # GPSLatitudeRef
                    ref = exif_data[gps_tags[1][2]:gps_tags[1][2]+1]
                    if ref == b'S':
                        lat = -lat
            if 4 in gps_tags:  # GPSLongitude
                lon = dms_to_dd(gps_tags[4][2])
                if 3 in gps_tags:  # GPSLongitudeRef
                    ref = exif_data[gps_tags[3][2]:gps_tags[3][2]+1]
                    if ref == b'W':
                        lon = -lon
            return lat, lon
        except Exception:
            return None, None
