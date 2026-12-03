import java.util.Arrays;

public class C17 {
    interface Canal {
        void gravar(byte[] dados);
        byte[] ler();
    }
    static final class Memoria implements Canal {
        private byte[] dados = new byte[0];
        public void gravar(byte[] dados) {
            this.dados = dados.clone();
        }
        public byte[] ler() {
            return dados.clone();
        }
    }
    static final class Arquivo {
        private final Canal canal;
        private final boolean inverter;
        private final boolean marcar;
        Arquivo(Canal canal, boolean inverter, boolean marcar) {
            this.canal = canal;
            this.inverter = inverter;
            this.marcar = marcar;
        }
        void salvar(byte[] original) {
            byte[] dados = original.clone();
            if (inverter) {
                for (int i = 0; i < dados.length; i++) dados[i] = (byte) ~dados[i];
            }
            if (marcar) {
                dados = Arrays.copyOf(dados, dados.length + 1);
                dados[dados.length - 1] = 42;
            }
            canal.gravar(dados);
        }
        byte[] abrir() {
            byte[] dados = canal.ler();
            if (marcar) {
                if (dados.length == 0 || dados[dados.length - 1] != 42)
                    throw new IllegalStateException("Marca inválida");
                dados = Arrays.copyOf(dados, dados.length - 1);
            }
            if (inverter) {
                for (int i = 0; i < dados.length; i++) dados[i] = (byte) ~dados[i];
            }
            return dados;
        }
    }
    public static void main(String[] args) {
        Canal canal = new Memoria();
        Arquivo arquivo = new Arquivo(canal, true, true);
        arquivo.salvar(new byte[] {10, 20, 30});
        System.out.println(Arrays.toString(canal.ler()));
        System.out.println(Arrays.toString(arquivo.abrir()));
    }
}
